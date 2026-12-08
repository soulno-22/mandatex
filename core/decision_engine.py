import json
from core.mandate_verifier import MandateVerifier
from core.intent_verifier import IntentVerifier
from core.actor_classifier import ActorClassifier
class DecisionEngine:
    def __init__(self):
        self.mandate_verifier = MandateVerifier()
        self.intent_verifier = IntentVerifier()
        self.actor_classifier = ActorClassifier()
        self.is_trained = False
        self.session_memory = {} 
        
    def train_actor_model(self, sessions):
        self.actor_classifier.train(sessions)
        self.is_trained = True
        
    def evaluate(self, session_id: str, locked_intent: dict, mandate: dict, proposed_txn: dict, telemetry: dict = None) -> dict:
        
        mandate_result = self.mandate_verifier.verify(mandate, proposed_txn)
        
        intent_result = self.intent_verifier.verify(locked_intent, proposed_txn)
        
        running_total = self.session_memory.get(session_id, 0) + proposed_txn.get("amount", 0)
        self.session_memory[session_id] = running_total
        
        exact_allowed = locked_intent.get("exact_amount", 0)
        max_allowed = locked_intent.get("max_amount", 0)
        
        split_payment_flag = False
        
        if running_total > exact_allowed:
            if proposed_txn.get("amount", 0) < exact_allowed:
                split_payment_flag = True
                intent_result["aligned"] = False
                if "INTENT_STATEFUL_SPLIT_DETECTED" not in intent_result["violations"]:
                    intent_result["violations"].append("INTENT_STATEFUL_SPLIT_DETECTED")

        reason_codes = []
        action = "ALLOW"
        trust_score = 100
        
        if not mandate_result["valid"]:
            action = "BLOCK"
            trust_score = 0
            reason_codes.extend(mandate_result["violations"])
        elif not intent_result["aligned"]:
            action = "BLOCK"
            trust_score = 10
            reason_codes.extend(intent_result["violations"])
            
        if not reason_codes:
            reason_codes.append("NO_VIOLATIONS_DETECTED")
            
        actor_class = "unknown"
        if telemetry and self.is_trained:
            actor_class = self.actor_classifier.predict(telemetry)

        return {
            "action": action,
            "trust_score": trust_score,
            "actor_class": actor_class,
            "reason_codes": reason_codes,
            "mandate_passed": mandate_result["valid"],
            "intent_passed": intent_result["aligned"]
        }