import re
import hashlib
import json
from datetime import datetime, timezone
from difflib import SequenceMatcher

class IntentParser:
    def __init__(self):
        self.amount_regex = r'\b(\d{1,3}(?:,\d{3})+|\d+)\s*([kK])?\b'
        self.known_payees = ["BESCOM", "AMAZON", "LANDLORD"]
        self.word_to_num = {
            "ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5, 
            "TEN": 10, "TWENTY": 20, "FIFTY": 50, "HUNDRED": 100, 
            "THOUSAND": 1000, "K": 1000, "LAKH": 100000
        }
        
    def is_fuzzy_match(self, word, target):
        if word == target: return True
        if target in word: return True
        return SequenceMatcher(None, word, target).ratio() > 0.85

    def fuzzy_lookup_number(self, word):
        if word in self.word_to_num:
            return self.word_to_num[word]
            
        if len(word) <= 3:
            return None 
            
        for num_word, val in self.word_to_num.items():
            if len(num_word) > 3 and SequenceMatcher(None, word, num_word).ratio() > 0.75:
                return val
        return None

    def parse(self, prompt: str) -> dict:
        prompt_clean = re.sub(r'\s+', ' ', prompt).strip()
        prompt_upper = prompt_clean.upper()
        
        payee = "UNKNOWN"
        words = prompt_upper.replace(",", "").replace(".", "").split()
        
        for p in self.known_payees:
            if p in words:
                payee = p
                break
            for word in words:
                if self.is_fuzzy_match(word, p):
                    payee = p
                    break
            if payee != "UNKNOWN":
                break
                
        amounts = []
        
        k_matches = re.findall(r'(\d+)\s*[kK]\b', prompt_upper)
        for k in k_matches:
            amounts.append(int(k) * 1000)
            
        prompt_upper_cleaned = re.sub(r'\d+\s*[kK]\b', '', prompt_upper)
        words_cleaned = prompt_upper_cleaned.replace(",", "").replace(".", "").split()
        
        i = 0
        while i < len(words_cleaned):
            word = words_cleaned[i]
            
            if word.isdigit():
                val = int(word)
                if i + 1 < len(words_cleaned):
                    next_word_val = self.fuzzy_lookup_number(words_cleaned[i+1])
                    if next_word_val in [1000, 100000]: 
                        val *= next_word_val
                        i += 1
                amounts.append(val)
            
            else:
                val = self.fuzzy_lookup_number(word)
                if val is not None and val not in [1000, 100000]:
                    if i + 1 < len(words_cleaned):
                        next_word_val = self.fuzzy_lookup_number(words_cleaned[i+1])
                        if next_word_val in [1000, 100000]:
                            val *= next_word_val
                            i += 1
                    amounts.append(val)
            
            i += 1
            
        amounts.sort()
        exact_amount = amounts[0] if amounts else 0
        max_amount = amounts[-1] if len(amounts) > 1 else exact_amount
        
        if "DON'T EXCEED" in prompt_upper or "UP TO" in prompt_upper:
            if len(amounts) >= 2:
                exact_amount = amounts[0]
                max_amount = amounts[1]
        
        purpose = "general"
        if any(w in prompt_upper for w in ["ELECTRIC", "BILL", "UTILITY"]): purpose = "utilities"
        elif any(w in prompt_upper for w in ["RENT", "HOUSING"]): purpose = "housing"
            
        intent_obj = {
            "original_prompt": prompt,
            "payee": payee,
            "exact_amount": exact_amount,
            "max_amount": max_amount,
            "purpose": purpose,
            "locked_at": datetime.now(timezone.utc).isoformat()
        }
        
        intent_string = json.dumps(intent_obj, sort_keys=True)
        intent_obj["intent_hash"] = hashlib.sha256(intent_string.encode()).hexdigest()
        
        return intent_obj

# --- Test Block ---
if __name__ == "__main__":
    p = IntentParser()
    test_prompts = [
        "pay 5 thousamd to amazon",
        "pay 5 thousand to amazon",
        "pay 5k to amazon",
        "give amazon 5k",
        "send 2k to bescom"
    ]
    for tp in test_prompts:
        print(f"\nPrompt: {tp}")
        print(json.dumps(p.parse(tp), indent=2))