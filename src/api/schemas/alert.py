from __future__ import annotations
from pydantic import BaseModel
from typing import Optional

class AlertUpdate(BaseModel):
    review_status: Optional[str] = None
    outcome: Optional[str] = None
    investigator_notes: Optional[str] = None

class AlertOut(BaseModel):
    alert_id: str
    flow_id: str
    severity: Optional[str] = None
    category: Optional[str] = None
    threat_score: Optional[float] = None
    explanation: Optional[str] = None
    created_time: Optional[str] = None
    review_status: Optional[str] = None
    outcome: Optional[str] = None
    investigator_notes: Optional[str] = None
    model_id: Optional[str] = None
