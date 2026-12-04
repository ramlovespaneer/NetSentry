from __future__ import annotations
from pydantic import BaseModel
from typing import Optional, Any
from .flow import FlowInput

class PredictRequest(BaseModel):
    flow: FlowInput

class BatchPredictRequest(BaseModel):
    flows: list[FlowInput]

class ExplainRequest(BaseModel):
    flow: FlowInput

class PredictionResponse(BaseModel):
    prediction: Any = None
    attack_probability: Optional[float] = None
    threat_score: Optional[float] = None
    severity: Optional[str] = None
    decision_status: str
    predicted_category: Optional[str] = None
    anomaly_score: Optional[float] = None
    explanation: Optional[str] = None
    alert_recommended: bool = False
    model_version: str = "netsentry-v1"
    feature_schema_version: str = "unsw-nb15-v1"
    preprocessing_version: str = "preproc-v1"
    flow_id: Optional[str] = None
    alert_id: Optional[str] = None
    dedup: Optional[str] = None
