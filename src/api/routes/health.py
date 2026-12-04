from fastapi import APIRouter
from ..services.detection_service import model_status
router = APIRouter()

@router.get("/")
def root():
    return {"status": "ok", "service": "NetSentry", "version": "1.0.0"}

@router.get("/models/status")
def models_status():
    return model_status()
