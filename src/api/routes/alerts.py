from fastapi import APIRouter
from fastapi.responses import JSONResponse
from ..schemas.alert import AlertUpdate
from ..services.alert_service import get_alerts, get_alert_by_id, update_alert_by_id
from ...alerts.manager import VALID_STATUSES, VALID_OUTCOMES

router = APIRouter()

@router.get("/alerts")
def list_alerts_route(limit: int = 100):
    return {"alerts": get_alerts(limit)}

@router.get("/alerts/{alert_id}")
def get_alert_route(alert_id: str):
    a = get_alert_by_id(alert_id)
    if not a:
        return JSONResponse(status_code=404, content={"error": {"code": "not_found", "message": "Alert not found", "details": {"alert_id": alert_id}}})
    return a

@router.patch("/alerts/{alert_id}")
def patch_alert_route(alert_id: str, update: AlertUpdate):
    if update.review_status and update.review_status not in VALID_STATUSES:
        return JSONResponse(status_code=422, content={"error": {"code": "invalid_status", "message": f"review_status must be one of {VALID_STATUSES}", "details": {}}})
    if update.outcome and update.outcome not in VALID_OUTCOMES:
        return JSONResponse(status_code=422, content={"error": {"code": "invalid_outcome", "message": f"outcome must be one of {VALID_OUTCOMES}", "details": {}}})
    updated = update_alert_by_id(alert_id, update.review_status, update.outcome, update.investigator_notes)
    if not updated:
        return JSONResponse(status_code=404, content={"error": {"code": "not_found", "message": "Alert not found", "details": {"alert_id": alert_id}}})
    return updated
