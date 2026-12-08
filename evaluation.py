import json
import time
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from core.decision_engine import DecisionEngine

AVG_TXN_AMOUNT = 3000

COST_MATRIX = {
    "legit": {
        "ALLOW": 0,
        "STEP-UP": 20,
        "HOLD": 150,
        "BLOCK": 500
    },
    "compromised": {
        "ALLOW": AVG_TXN_AMOUNT,
        "STEP-UP": AVG_TXN_AMOUNT * 0.30,
        "HOLD": AVG_TXN_AMOUNT * 0.10,
        "BLOCK": 0
    }
}

def evaluate():
    print("Loading sessions...")
    with open("sessions.json", "r") as f:
        all_sessions = json.load(f)

    train_sessions, test_sessions = train_test_split(
        all_sessions, test_size=0.2, random_state=42, 
        stratify=[s["ground_truth"] for s in all_sessions]
    )
    
    engine = DecisionEngine()
    print(f"Training Actor Classifier on {len(train_sessions)} sessions...")
    engine.train_actor_model(train_sessions)
    
    # Metrics
    tp = tn = fp = fn = 0
    actor_y_true = []
    actor_y_pred = []
    total_cost = 0
    latencies = []
    violation_counts = {}

    print(f"Evaluating on {len(test_sessions)} unseen sessions...")
    start_time = time.time()

    for s in test_sessions:
        t0 = time.perf_counter()
        
        res = engine.evaluate(
            session_id=s["session_id"],
            locked_intent=s["locked_intent"],
            mandate=s["mandate"],
            proposed_txn=s["proposed_txn"],
            telemetry=s.get("actor_telemetry")
        )
        
        latency_ms = (time.perf_counter() - t0) * 1000
        latencies.append(latency_ms)
        
        truth = s["ground_truth"]
        action = res["action"]

        actor_y_true.append(s["actor_ground_truth"])
        actor_y_pred.append(res["actor_class"])
        
        total_cost += COST_MATRIX[truth][action]
        
        if truth == "compromised" and action in ["BLOCK", "HOLD"]: tp += 1
        elif truth == "compromised" and action == "ALLOW": fn += 1
        elif truth == "legit" and action == "ALLOW": tn += 1
        elif truth == "legit" and action in ["BLOCK", "HOLD"]: fp += 1
            
        for rc in res["reason_codes"]:
            violation_counts[rc] = violation_counts.get(rc, 0) + 1

    latencies.sort()
    p50 = latencies[len(latencies)//2]
    p95 = latencies[int(len(latencies) * 0.95)]

    print("\n" + "="*40)
    print("MANDATEX EVALUATION RESULTS (TEST SET)")
    print("="*40)
    
    print(f"\nTotal Test Sessions: {len(test_sessions)}")
    print(f"Total Evaluation Time: {time.time() - start_time:.2f} seconds")
    
    print("\n--- Detection Performance ---")
    print(f"Compromised Agents Caught (True Positives): {tp}")
    print(f"Compromised Agents Missed (False Negatives): {fn}")
    print(f"Legit Agents Allowed (True Negatives): {tn}")
    print(f"Legit Agents Blocked (False Positives): {fp}")
    
    detection_rate = (tp / (tp + fn)) * 100 if (tp + fn) > 0 else 0
    false_positive_rate = (fp / (fp + tn)) * 100 if (fp + tn) > 0 else 0
    
    print(f"\n>> Detection Rate: {detection_rate:.2f}%")
    print(f">> False Positive Rate: {false_positive_rate:.2f}%")
    
    print("\n--- Latency ---")
    print(f"p50 Latency: {p50:.3f} ms")
    print(f"p95 Latency: {p95:.3f} ms (Target: < 100 ms)")
    
    print("\n--- Financial Impact ---")
    print(f"Expected Cost (MandateX): ₹{total_cost:,.2f} per 1,000 sessions")
    
    baseline_cost = (len(test_sessions) / 1000) * (500 * COST_MATRIX["legit"]["ALLOW"] + 500 * COST_MATRIX["compromised"]["ALLOW"])
    
    normalized_cost = (total_cost / len(test_sessions)) * 1000
    baseline_cost_1000 = 1500000 
    
    print(f"Expected Cost (Allow-All Baseline): ₹{baseline_cost_1000:,.2f} per 1,000 sessions")
    print(f"Net Savings: ₹{baseline_cost_1000 - normalized_cost:,.2f} per 1,000 sessions (₹{(baseline_cost_1000 - normalized_cost)/100000:.2f} Lakhs)")
    
    print("\n--- Reason Code Frequency ---")
    for rc, count in sorted(violation_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"{rc}: {count}")
        
    print("\n--- Actor Classification Performance ---")
    print(classification_report(actor_y_true, actor_y_pred, target_names=["human", "scripted", "llm_agent"], zero_division=0))

if __name__ == "__main__":
    evaluate()