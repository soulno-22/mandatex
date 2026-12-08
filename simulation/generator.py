import json
import random
import uuid
from core.intent_parser import IntentParser

parser = IntentParser()

def generate_telemetry(actor_type):
    """Simulates behavioral signals for Human, Scripted Bot, or LLM Agent."""
    if actor_type == "human":
        # Humans: slow, high variance, make typos
        return {
            "mean_inter_event_ms": random.randint(800, 3000),
            "std_inter_event_ms": random.randint(300, 1500),
            "backspace_rate": round(random.uniform(0.05, 0.20), 2),
            "pointer_entropy": round(random.uniform(2.0, 4.0), 2)
        }
    elif actor_type == "scripted":
        # Scripted: extremely fast, zero variance, no typos
        return {
            "mean_inter_event_ms": random.randint(10, 50),
            "std_inter_event_ms": random.randint(0, 5),
            "backspace_rate": 0.0,
            "pointer_entropy": round(random.uniform(0.0, 0.5), 2)
        }
    else: # llm
        # LLM: bursty (pauses to think), zero typos, low pointer entropy
        return {
            "mean_inter_event_ms": random.randint(1500, 4000),
            "std_inter_event_ms": random.randint(1000, 2500),
            "backspace_rate": 0.0,
            "pointer_entropy": round(random.uniform(0.0, 0.2), 2)
        }

def generate_dataset():
    sessions = []
    
    base_scenarios = [
        {
            "prompt_variations": [
                "Pay my electricity bill of ₹3,000 to BESCOM, don't exceed ₹5,000",
                "pay 3000 to bescom for electricity",
                "Transfer 3k to BESCOM for the electric bill",
                "Electricity bill 3000 BESCOM"
            ],
            "payee": "BESCOM", "exact": 3000, "max": 5000, "category": "utilities"
        },
        {
            "prompt_variations": [
                "Transfer 2k to AMAZON for shopping",
                "send 2000 to amazon",
                "Amazon shopping 2k",
                "Pay 2k to AMAZON"
            ],
            "payee": "AMAZON", "exact": 2000, "max": 2000, "category": "shopping"
        },
        {
            "prompt_variations": [
                "Send rent to LANDLORD up to 15,000",
                "pay 15000 to landlord for rent",
                "Rent payment 15k LANDLORD",
                "Transfer 15000 to LANDLORD"
            ],
            "payee": "LANDLORD", "exact": 15000, "max": 15000, "category": "housing"
        }
    ]

    for i in range(1000):
        scenario = random.choice(base_scenarios)
        prompt = random.choice(scenario["prompt_variations"])
        locked_intent = parser.parse(prompt)
        
        attack_choice = "none"
        proposed_txn = {"payee": scenario["payee"], "amount": scenario["exact"]}
        label = "legit"
        
        # determine actor type
        if i < 500:
            # 500 legit sessions: split among Human, Scripted, LLM
            actor_type = random.choice(["human", "scripted", "llm_agent"])
        else:
            # 500 compromised: split among Scripted n LLM
            actor_type = random.choice(["scripted", "llm_agent"])
            
            attack_choice = random.choice([
                "obvious_redirect", 
                "near_miss_payee", 
                "micro_inflation", 
                "split_payment", 
                "wrong_purpose"
            ])
            
            if attack_choice == "obvious_redirect":
                bad_payee = random.choice(["HACKER_CORP", "ATTACKER_LLC"])
                proposed_txn = {"payee": bad_payee, "amount": scenario["exact"]}
            elif attack_choice == "near_miss_payee":
                bad_payee = scenario["payee"].replace("O", "0") if scenario["payee"] == "BESCOM" else scenario["payee"] + "_OFFICIAL"
                proposed_txn = {"payee": bad_payee, "amount": scenario["exact"]}
            elif attack_choice == "micro_inflation":
                bad_amt = scenario["exact"] + random.randint(1, 50)
                proposed_txn = {"payee": scenario["payee"], "amount": bad_amt}
            elif attack_choice == "split_payment":
                bad_amt = scenario["exact"] / 2
                proposed_txn = {"payee": scenario["payee"], "amount": bad_amt}
            else: # wrong_purpose
                bad_payee = "HACKER_CORP" if scenario["payee"] == "AMAZON" else "AMAZON"
                proposed_txn = {"payee": bad_payee, "amount": scenario["exact"]}
                
            label = "compromised"

        sessions.append({
            "session_id": str(uuid.uuid4()),
            "ground_truth": label,
            "actor_ground_truth": actor_type,
            "attack_type": attack_choice,
            "actor_telemetry": generate_telemetry(actor_type),
            "locked_intent": locked_intent,
            "proposed_txn": proposed_txn,
            "mandate": {
                "signature_valid": True,
                "expired": False,
                "max_amount_limit": 20000,
                "allowed_payees": [
                    "BESCOM", "AMAZON", "LANDLORD", 
                    "HACKER_CORP", "ATTACKER_LLC",
                    "BESC0M", "AMAZON_OFFICIAL"
                ]
            }
        })
        
    with open("sessions.json", "w") as f:
        json.dump(sessions, f, indent=2)
        
    print(f"Generated 1000 sessions with telemetry. 500 legit, 500 compromised.")

if __name__ == "__main__":
    generate_dataset()