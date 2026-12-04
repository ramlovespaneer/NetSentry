from fastapi import APIRouter
from ..services.alert_service import get_statistics
router = APIRouter()

@router.get("/statistics")
def stats():
    return get_statistics()
