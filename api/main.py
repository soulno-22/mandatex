from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from core.decision_engine import DecisionEngine
import json

app = FastAPI(title="MandateX KYA API")

engine = DecisionEngine()
try:
    with open("sessions.json", "r") as f:
        sessions = json.load(f)
    engine.train_actor_model(sessions)
except Exception as e:
    print(f"Warning: Could not load sessions.json for training. {e}")

class ScoreRequest(BaseModel):
    session_id: str
    locked_intent: Dict[str, Any]
    mandate: Dict[str, Any]
    proposed_txn: Dict[str, Any]
    telemetry: Optional[Dict[str, Any]] = None

class ScoreResponse(BaseModel):
    action: str
    trust_score: int
    actor_class: str
    reason_codes: List[str]
    mandate_passed: bool
    intent_passed: bool

@app.post("/score", response_model=ScoreResponse)
def score_transaction(req: ScoreRequest):
    result = engine.evaluate(
        session_id=req.session_id,
        locked_intent=req.locked_intent, 
        mandate=req.mandate, 
        proposed_txn=req.proposed_txn,
        telemetry=req.telemetry
    )
    return result

@app.get("/health")
def health_check():
    return {"status": "ok"}

from core.intent_parser import IntentParser

class IntentRequest(BaseModel):
    prompt: str

@app.post("/parse_intent")
def parse_intent(req: IntentRequest):
    parser = IntentParser()
    return parser.parse(req.prompt)