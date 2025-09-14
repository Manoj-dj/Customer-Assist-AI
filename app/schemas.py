from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Alert(BaseModel):
    kiosk_id: Optional[str] = "kiosk-1"
    alert_type: Optional[str] = None
    confidence: Optional[float] = None
    message: Optional[str] = None
    timestamp: Optional[str] = None
    
    def __init__(self, **data):
        if 'timestamp' not in data:
            data['timestamp'] = datetime.now().isoformat()
        super().__init__(**data)

class SystemStatus(BaseModel):
    status: str
    active_connections: int
    processing_fps: Optional[float] = None
    model_loaded: bool
    camera_connected: bool

class AlertResponse(BaseModel):
    status: str
    message: str
