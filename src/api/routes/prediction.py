from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from ..schemas.prediction import PredictRequest, BatchPredictRequest, ExplainRequest
from ..services.detection_service import predict_flow
from ..services.alert_service import persist_prediction

router = APIRouter()

@router.post("/predict")
def predict(req: PredictRequest, request: Request):
    flow = req.flow.model_dump(exclude_none=False)
    decision = predict_flow(flow)
    if decision.get("decision_status") == "rejected":
        return JSONResponse(status_code=422, content={"error": {"code": "rejected", "message": decision.get("rejection_reason", "schema validation failed"), "details": decision}})
    persisted = persist_prediction(flow, decision)
    return {**decision, **persisted}

@router.post("/predict/batch")
def predict_batch(req: BatchPredictRequest):
    if len(req.flows) > 1000:
        return JSONResponse(status_code=413, content={"error": {"code": "batch_too_large", "message": "Batch exceeds 1000", "details": {}}})
    results = []
    for f in req.flows:
        flow = f.model_dump(exclude_none=False)
        d = predict_flow(flow)
        p = persist_prediction(flow, d) if d.get("decision_status") != "rejected" else {"dedup": None, "alert_id": None}
        results.append({**d, **p})
    return {"results": results, "count": len(results)}

@router.post("/explain")
def explain(req: ExplainRequest):
    flow = req.flow.model_dump(exclude_none=False)
    decision = predict_flow(flow)
    return {"explanation": decision.get("explanation"), "decision": decision}
