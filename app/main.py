from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .api import router
from .websocket_manager import manager
from .models import ModelManager
from .video import VideoCapture
from .inference import InferenceEngine
from .alerts import AlertStateMachine
from .schemas import Alert
import asyncio
import json
import cv2
import os

app = FastAPI(title="Smart Kiosk AI Backend", version="1.0.0")

# CORS middleware for frontend connectivity
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include REST API routes FIRST (before static files)
app.include_router(router)

# Global instances
model_manager = None
video_capture = None
inference_engine = None
alert_machine = None

@app.on_event("startup")
async def startup_event():
    global model_manager, video_capture, inference_engine, alert_machine
    
    try:
        # Initialize YOLO model (CPU inference)
        model_manager = ModelManager(r"models\best (3).pt", device="cpu")  # Fixed path
        model_manager.load_model()
        print("✅ YOLO model loaded successfully")
        
        # Initialize video capture (replace with your ESP32-CAM IP)
        ESP32_CAM_URL = "http://10.163.142.123:81/stream"
        video_capture = VideoCapture(ESP32_CAM_URL)
        print("✅ Video capture initialized")
        
        # Initialize inference engine
        inference_engine = InferenceEngine(
            model_manager, 
            target_classes=["confusion", "frustration"]
        )
        print("✅ Inference engine initialized")
        
        # Initialize alert state machine
        alert_machine = AlertStateMachine(cooldown_epochs=30)
        print("✅ Alert state machine initialized")
        
        # Start video capture task
        asyncio.create_task(video_capture.start_capture())
        print("✅ Video capture task started")
        
        # Start main processing loop
        asyncio.create_task(main_processing_loop())
        print("✅ Main processing loop started")
        
    except Exception as e:
        print(f"❌ Startup error: {e}")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Smart Kiosk Backend is running"}

@app.websocket("/ws/alerts")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except Exception as e:
        print(f"WebSocket error: {e}")
        await manager.disconnect(websocket)

async def main_processing_loop():
    """Main emotion detection processing loop"""
    global video_capture, inference_engine, alert_machine
    
    while True:
        try:
            # Get latest frame from video capture
            if video_capture is None or inference_engine is None or alert_machine is None:
                await asyncio.sleep(1)
                continue
                
            frames = video_capture.get_latest_frames()
            
            if frames:
                latest_frame = frames[-1]
                
                # Run YOLO inference
                results = inference_engine.predict(latest_frame)
                
                # Extract detected classes
                detected_classes = []
                for result in results:
                    if result.boxes is not None:
                        for box in result.boxes:
                            class_id = int(box.cls.item())
                            confidence = box.conf.item()
                            class_name = result.names[class_id]
                            
                            # Filter by confidence threshold
                            if confidence > 0.75:
                                detected_classes.append(class_name)
                
                # Update prediction buffer
                inference_engine.update_pred_buffer(detected_classes)
                
                # Check for alert condition (5 consecutive detections)
                alert_triggered = inference_engine.check_alert()
                
                # Update alert state machine
                alert_status = alert_machine.update(alert_triggered)
                
                # Send alert if needed
                if alert_status == "alert":
                    alert_data = Alert(
                        kiosk_id="kiosk-1",
                        alert_type="confusion_frustration",
                        confidence=max([0.8 if cls in ["confusion", "frustration"] else 0 for cls in detected_classes] + [0.0]),
                        message="Customer needs assistance - confusion/frustration detected"
                    )
    
                    # Broadcast alert to all connected WebSocket clients
                    await manager.broadcast(json.dumps(alert_data.dict()))

        except Exception as e:
            print(f"Error in processing loop: {e}")
        
        # Sleep to control processing rate
        await asyncio.sleep(0.1)  # 10 FPS processing rate

# Mount static files AFTER all routes are defined
# This ensures API routes have priority over static file serving
if os.path.exists("frontend"):
    app.mount("/static", StaticFiles(directory="frontend"), name="static")
    
    # Serve index.html at root only if no other routes match
    @app.get("/")
    async def serve_frontend():
        from fastapi.responses import FileResponse
        return FileResponse("frontend/index.html")
else:
    @app.get("/")
    async def root():
        return {"message": "Smart Kiosk AI Backend is running. Frontend not found."}
