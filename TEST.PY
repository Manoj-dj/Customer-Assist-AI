import cv2
import numpy as np
from ultralytics import YOLO
import time

def preprocess_frame(frame):
    """
    Preprocess frame for YOLO inference - matches your training preprocessing
    Resizes with letterboxing (black padding) to 640x640
    """
    target_size = 640
    height, width = frame.shape[:2]
    
    # Calculate scaling factor
    scale = min(target_size/width, target_size/height)
    
    # Calculate new dimensions
    new_width = int(width * scale)
    new_height = int(height * scale)
    
    # Resize frame
    frame_resized = cv2.resize(frame, (new_width, new_height))
    
    # Create letterboxed frame (640x640) with black padding
    letterbox_frame = np.zeros((target_size, target_size, 3), dtype=np.uint8)
    
    # Calculate padding offsets
    x_offset = (target_size - new_width) // 2
    y_offset = (target_size - new_height) // 2
    
    # Place resized frame in center
    letterbox_frame[y_offset:y_offset+new_height, 
                   x_offset:x_offset+new_width] = frame_resized
    
    return letterbox_frame

def test_stream_with_predictions():
    """
    Test ESP32-CAM stream and run YOLO predictions on 5 frames
    """
    # Load your trained YOLO model
    print("🔄 Loading YOLO model...")
    model_path = r"models\best (3).pt"  # Update path if needed
    
    try:
        model = YOLO(model_path)
        model.model.to('cpu')  # Use CPU for inference
        print("✅ YOLO model loaded successfully!")
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        return
    
    # ESP32-CAM stream URL
    stream_url = 'http://10.163.142.123:81/stream'
    
    print(f"🔄 Connecting to ESP32-CAM: {stream_url}")
    cap = cv2.VideoCapture(stream_url)
    
    if not cap.isOpened():
        print("❌ Failed to connect to ESP32-CAM stream")
        return
    
    print("✅ Successfully connected to ESP32-CAM!")
    
    # Capture 5 frames
    frames = []
    print("\n📹 Capturing 5 frames...")
    
    for i in range(5):
        ret, frame = cap.read()
        if not ret:
            print(f"❌ Failed to read frame {i+1}")
            break
        
        frames.append(frame)
        print(f"✅ Frame {i+1} captured: {frame.shape}")
        time.sleep(0.5)  # Small delay between captures
    
    cap.release()
    print(f"\n🎯 Successfully captured {len(frames)} frames")
    
    # Run predictions on each frame
    print("\n🧠 Running YOLO predictions on each frame...")
    print("=" * 60)
    
    for idx, frame in enumerate(frames, 1):
        print(f"\n📊 FRAME {idx} ANALYSIS:")
        print("-" * 30)
        
        # Preprocess frame
        preprocessed_frame = preprocess_frame(frame)
        
        # Run YOLO inference
        try:
            results = model(preprocessed_frame, imgsz=640, conf=0.5, device='cpu', verbose=False)
            
            # Extract detections
            detections = []
            total_detections = 0
            
            for result in results:
                if result.boxes is not None:
                    for box in result.boxes:
                        class_id = int(box.cls.item())
                        confidence = box.conf.item()
                        class_name = result.names[class_id]
                        
                        # Filter by confidence threshold
                        if confidence > 0.5:
                            detections.append((class_name, confidence))
                            total_detections += 1
            
            # Print results
            if detections:
                print(f"🎯 Found {total_detections} detection(s):")
                for emotion, conf in detections:
                    print(f"   • {emotion}: {conf:.3f} ({conf*100:.1f}%)")
                
                # Check for target emotions
                target_emotions = ['confusion', 'frustration']
                found_targets = [emotion for emotion, conf in detections if emotion in target_emotions]
                
                if found_targets:
                    print(f"🚨 TARGET EMOTIONS DETECTED: {found_targets}")
                else:
                    print("ℹ️  No target emotions (confusion/frustration) detected")
            else:
                print("ℹ️  No emotions detected (confidence < 50%)")
                
        except Exception as e:
            print(f"❌ Error during inference: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Test completed successfully!")

if __name__ == "__main__":
    test_stream_with_predictions()
