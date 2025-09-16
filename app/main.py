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
    global video_capture, inference_engine, alert_machine
    
    frame_count = 0
    detection_count = 0
    
    while True:
        try:
            if video_capture is None or inference_engine is None or alert_machine is None:
                await asyncio.sleep(1)
                continue
                
            frames = video_capture.get_latest_frames()
            
            if frames:
                frame_count += 1
                latest_frame = frames[-1]
                
                print(f"Frame {frame_count}: Processing frame of size {latest_frame.shape}")
                
                results = inference_engine.predict(latest_frame)
                
                detected_classes = []
                all_detections = []
                
                for result in results:
                    if result.boxes is not None:
                        print(f"Found {len(result.boxes)} detections in frame {frame_count}")
                        
                        for i, box in enumerate(result.boxes):
                            class_id = int(box.cls.item())
                            confidence = box.conf.item()
                            class_name = result.names[class_id]
                            
                            all_detections.append({
                                'class_name': class_name,
                                'class_id': class_id, 
                                'confidence': confidence
                            })
                            
                            print(f"  Detection {i+1}: {class_name} (ID:{class_id}) - {confidence:.3f} confidence")
                            
                            if confidence > 0.5:
                                detected_classes.append(class_name)
                                if class_name.lower() in ["confusion", "frustration"]:
                                    detection_count += 1
                                    print(f"TARGET EMOTION DETECTED: {class_name} ({confidence:.3f})")
                    else:
                        print(f"No detections in frame {frame_count}")
                
                target_emotions_found = [cls for cls in detected_classes if cls.lower() in ['confusion', 'frustration']]
                
                print(f"Frame {frame_count} Summary:")
                print(f"   - Total detections: {len(all_detections)}")
                print(f"   - Target emotions found: {target_emotions_found}")
                print(f"   - All detections: {detected_classes}")
                
                inference_engine.update_pred_buffer(detected_classes)
                
                buffer_status = inference_engine.get_buffer_status()
                print(f"Buffer Status: {buffer_status}")
                
                alert_triggered = inference_engine.check_alert()
                print(f"Alert triggered: {alert_triggered}")
                
                alert_status = alert_machine.update(alert_triggered)
                print(f"Alert status: {alert_status}")
                
                # FIXED: Move everything inside the if block
                if alert_status == "alert":
                    target_confidences = []
                    for result in results:
                        if result.boxes is not None:
                            for box in result.boxes:
                                class_name = result.names[int(box.cls.item())]
                                confidence = box.conf.item()
                                if class_name.lower() in ["confusion", "frustration"]:
                                    target_confidences.append(confidence)
                    
                    confidence_score = max(target_confidences) if target_confidences else 0.8
                    
                    alert_data = Alert(
                        kiosk_id="kiosk-1",
                        alert_type="confusion_frustration",
                        confidence=confidence_score,
                        message="Customer needs assistance - confusion/frustration detected"
                    )
                    
                    print(f"SENDING ALERT: {alert_data.dict()}")
                    await manager.broadcast_alert(alert_data.dict())
                    print("Alert broadcasted to WebSocket clients")
                
                if frame_count % 50 == 0:
                    print(f"SUMMARY after {frame_count} frames:")
                    print(f"   - Target emotion detections: {detection_count}")
                    print(f"   - Detection rate: {(detection_count/frame_count*100):.1f}%")
                    print(f"   - Current buffer: {list(inference_engine.prediction_buffer)}")
                    print("-" * 60)
                        
            else:
                print("No frames available from video capture")

        except Exception as e:
            print(f"Error in processing loop: {e}")
            import traceback
            traceback.print_exc()
        
        await asyncio.sleep(0.1)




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
