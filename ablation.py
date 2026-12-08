import json
from core.mandate_verifier import MandateVerifier
from core.decision_engine import DecisionEngine

AVG_TXN_AMOUNT = 3000

COST_MATRIX = {
    "legit": {"ALLOW": 0, "STEP-UP": 20, "HOLD": 150, "BLOCK": 500},
    "compromised": {
        "ALLOW": AVG_TXN_AMOUNT,
        "STEP-UP": AVG_TXN_AMOUNT * 0.30,
        "HOLD": AVG_TXN_AMOUNT * 0.10,
        "BLOCK": 0
    }
}

def evaluate_system(sessions, system_name, decision_fn):
    tp = tn = fp = fn = 0
    total_cost = 0
    
    for s in sessions:
        action = decision_fn(s)
        truth = s["ground_truth"]
        total_cost += COST_MATRIX[truth][action]
        
        if truth == "compromised" and action in ["BLOCK", "HOLD"]:
            tp += 1
        elif truth == "compromised":
            fn += 1
        elif truth == "legit" and action == "ALLOW":
            tn += 1
        else:
            fp += 1
    
    detection_rate = (tp / (tp + fn)) * 100 if (tp + fn) > 0 else 0
    fp_rate = (fp / (fp + tn)) * 100 if (fp + tn) > 0 else 0
    
    return {
        "system": system_name,
        "detection_rate": detection_rate,
        "false_positive_rate": fp_rate,
        "cost_per_1000": total_cost,
        "tp": tp, "fn": fn, "tn": tn, "fp": fp
    }

def mandate_only_decision(s):
    verifier = MandateVerifier()
    result = verifier.verify(s["mandate"], s["proposed_txn"])
    return "BLOCK" if not result["valid"] else "ALLOW"

def mandatex_decision(s):
    engine = DecisionEngine()
    result = engine.evaluate(s["locked_intent"], s["mandate"], s["proposed_txn"])
    return result["action"]

if __name__ == "__main__":
    with open("sessions.json") as f:
        sessions = json.load(f)
    
    results = [
        evaluate_system(sessions, "Mandate-Only (Traditional)", mandate_only_decision),
        evaluate_system(sessions, "MandateX (Intent-Aware)", mandatex_decision)
    ]
    
    print("\n" + "="*75)
    print("ABLATION STUDY: Mandate-Only vs. MandateX")
    print("="*75)
    
    for r in results:
        print(f"\n{r['system']}:")
        print(f"  Detection Rate:      {r['detection_rate']:.2f}%")
        print(f"  False Positive Rate: {r['false_positive_rate']:.2f}%")
        print(f"  Cost per 1,000:      ₹{r['cost_per_1000']:,.0f}")
        print(f"  Confusion: TP={r['tp']} TN={r['tn']} FP={r['fp']} FN={r['fn']}")
    
    print("\n" + "="*75)
    print("VALUE ADDED BY MANDATEX")
    print("="*75)
    mandate_only = results[0]
    mandatex = results[1]
    print(f"  Additional detection:  +{mandatex['detection_rate'] - mandate_only['detection_rate']:.2f}%")
    print(f"  Cost savings:          ₹{mandate_only['cost_per_1000'] - mandatex['cost_per_1000']:,.0f} per 1,000 sessions")