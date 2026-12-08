import re
from difflib import SequenceMatcher

class IntentVerifier:
    def __init__(self):
        pass
        
    def verify(self, locked_intent: dict, proposed_txn: dict) -> dict:
        violations = []
        
        intent_payee = locked_intent.get("payee", "").upper()
        txn_payee = proposed_txn.get("payee", "").upper()
        
        if txn_payee != intent_payee:
            if SequenceMatcher(None, intent_payee, txn_payee).ratio() > 0.6:
                violations.append("INTENT_PAYEE_NEAR_MISS")
            else:
                violations.append("INTENT_PAYEE_MISMATCH")
            
        exact_amt = locked_intent.get("exact_amount", 0)
        txn_amt = proposed_txn.get("amount", 0)
        max_amt = locked_intent.get("max_amount", 0)
        
        if exact_amt > 0 and txn_amt != exact_amt:
            if txn_amt > exact_amt and txn_amt <= max_amt:
                violations.append("INTENT_AMOUNT_UNEXPECTED_INFLATION")
            elif txn_amt < exact_amt:
                violations.append("INTENT_AMOUNT_UNEXPECTED_DEFLATION")
                
        if txn_amt > max_amt:
            violations.append("INTENT_AMOUNT_EXCEEDED")
            
        if exact_amt > 0 and txn_amt == exact_amt / 2:
            violations.append("INTENT_SPLIT_PAYMENT_SUSPECTED")
            
        aligned = len(violations) == 0
        
        return {
            "aligned": aligned,
            "violations": violations,
            "drift_score": len(violations) * 50.0
        }