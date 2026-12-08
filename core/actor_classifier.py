import lightgbm as lgb
import numpy as np

class ActorClassifier:
    def __init__(self):
        self.model = None
        self.feature_names = [
            "mean_inter_event_ms", 
            "std_inter_event_ms", 
            "backspace_rate", 
            "pointer_entropy"
        ]
        
    def train(self, sessions):
        X = []
        y = []
        label_map = {"human": 0, "scripted": 1, "llm_agent": 2}
        
        for s in sessions:
            telemetry = s["actor_telemetry"]
            X.append([telemetry[f] for f in self.feature_names])
            y.append(label_map[s["actor_ground_truth"]])
            
        self.model = lgb.LGBMClassifier(n_estimators=50, max_depth=3, verbose=-1)
        self.model.fit(np.array(X), np.array(y))
        
    def predict(self, telemetry):
        X = np.array([[telemetry[f] for f in self.feature_names]])
        pred = int(self.model.predict(X)[0])
        return ["human", "scripted", "llm_agent"][pred]