from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from .schemas import Alert, AlertResponse, SystemStatus
from .websocket_manager import manager
import json
import logging

router = APIRouter(prefix="/api/v1", tags=["Smart Kiosk API"])
logger = logging.getLogger(__name__)

@router.get("/alerts/status", response_model=SystemStatus)
async def get_system_status():
    """Get current system status"""
    return SystemStatus(
        status="running",
        active_connections=len(manager.active_connections),
        model_loaded=True,  # You can make this dynamic
        camera_connected=True  # You can make this dynamic
    )

@router.post("/alerts/send", response_model=AlertResponse)
async def send_alert(alert: Alert):
    """Manually send alert (for testing)"""
    try:
        await manager.broadcast_alert(alert.dict())
        logger.info(f"Alert sent: {alert.dict()}")
        return AlertResponse(status="success", message="Alert broadcasted successfully")
    except Exception as e:
        logger.error(f"Failed to send alert: {e}")
        raise HTTPException(status_code=500, detail="Failed to send alert")

@router.get("/alerts/history")
async def get_alert_history():
    """Get recent alert history (placeholder - implement if needed)"""
    return {"alerts": [], "message": "Alert history not implemented (no database storage)"}

@router.get("/config")
async def get_configuration():
    return {
        "target_classes": ["Confusion", "Frustration"],  # Match model output case
        "consecutive_predictions_needed": 5,
        "confidence_threshold": 0.5,  # Match actual backend threshold
        "processing_fps": 10,
        "cooldown_epochs": 30
    }

