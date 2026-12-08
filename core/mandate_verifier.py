class MandateVerifier:
    def __init__(self):
        pass
        
    def verify(self, mandate: dict, proposed_txn: dict) -> dict:
        """
        Simulates an AP2-aligned mandate verification.
        Checks signature, expiry, max amount, and allowed payees.
        """
        violations = []
        
        if not mandate.get("signature_valid", False):
            violations.append("MANDATE_SIGNATURE_INVALID")
            
        if mandate.get("expired", False):
            violations.append("MANDATE_EXPIRED")
            
        if proposed_txn.get("amount", 0) > mandate.get("max_amount_limit", 0):
            violations.append("MANDATE_AMOUNT_EXCEEDED")
            
        allowed_payees = [p.upper() for p in mandate.get("allowed_payees", [])]
        if proposed_txn.get("payee", "").upper() not in allowed_payees:
            violations.append("MANDATE_PAYEE_NOT_ALLOWED")
            
        valid = len(violations) == 0
        
        return {
            "valid": valid,
            "violations": violations
        }

# --- Test ---
if __name__ == "__main__":
    import json
    verifier = MandateVerifier()
    
    broad_mandate = {
        "signature_valid": True,
        "expired": False,
        "max_amount_limit": 5000,
        "allowed_payees": ["BESCOM", "HACKER_CORP"] 
    }
    
    print("=== Mandate Check: Prompt-Injected Agent ===")
    malicious_txn = {"payee": "HACKER_CORP", "amount": 3000}
    print(json.dumps(verifier.verify(broad_mandate, malicious_txn), indent=2))