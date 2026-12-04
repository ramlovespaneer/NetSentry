"""Alert generation (§15.2): validated-rule triggers, lifecycle new->under_investigation->reviewed->closed."""
from __future__ import annotations
import hashlib
from datetime import datetime, timezone

VALID_STATUSES = ["new", "under_investigation", "reviewed", "closed"]
VALID_OUTCOMES = ["true_positive", "false_positive", "benign_expected", "undetermined"]

def make_alert_id(flow_id: str) -> str:
    return "ALERT-" + hashlib.sha256(flow_id.encode()).hexdigest()[:12].upper()

def should_alert(decision: dict) -> bool:
    return bool(decision.get("alert_recommended"))

def build_alert(flow_id: str, decision: dict, model_id: str = "netsentry-v1") -> dict:
    return {"alert_id": make_alert_id(flow_id), "flow_id": flow_id,
            "severity": decision.get("severity"), "category": decision.get("predicted_category") or decision.get("prediction"),
            "threat_score": decision.get("threat_score"), "explanation": decision.get("explanation"),
            "created_time": datetime.now(timezone.utc).isoformat(), "review_status": "new",
            "outcome": None, "investigator_notes": None, "model_id": model_id}

class AlertManager:
    """Thin wrapper used by API service; persistence lives in src/utils/db.py."""
    def __init__(self, conn): self.conn = conn
    def create_from_decision(self, flow_id: str, decision: dict):
        from ..utils.db import insert_alert
        if not should_alert(decision):
            return None
        alert = build_alert(flow_id, decision)
        insert_alert(self.conn, alert)
        return alert
