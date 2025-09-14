import cv2
import numpy as np
from collections import deque
from typing import List, Any

class InferenceEngine:
    def __init__(self, model_manager, target_classes: List[str] = None):
        self.model_manager = model_manager
        self.target_classes = target_classes or ["confusion", "frustration"]
        self.buffer_size = 5  # Consecutive predictions needed for alert
        self.prediction_buffer = deque(maxlen=self.buffer_size)
    
    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        """
        Preprocess frame for YOLO inference
        Based on your training configuration: 640x640, auto-orient, resize with black edges
        """
        # Resize maintaining aspect ratio (letterboxing)
        height, width = frame.shape[:2]
        
        # Calculate scaling factor
        scale = min(640/width, 640/height)
        
        # Calculate new dimensions
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        # Resize frame
        frame_resized = cv2.resize(frame, (new_width, new_height))
        
        # Create letterboxed frame (640x640) with black padding
        letterbox_frame = np.zeros((640, 640, 3), dtype=np.uint8)
        
        # Calculate padding offsets
        x_offset = (640 - new_width) // 2
        y_offset = (640 - new_height) // 2
        
        # Place resized frame in center
        letterbox_frame[y_offset:y_offset+new_height, 
                      x_offset:x_offset+new_width] = frame_resized
        
        return letterbox_frame
    
    def predict(self, frame: np.ndarray) -> Any:
        """Run YOLO inference on preprocessed frame"""
        preprocessed_frame = self.preprocess(frame)
        results = self.model_manager.predict([preprocessed_frame])
        return results
    
    def update_pred_buffer(self, detected_classes: List[str]):
        """Update sliding window buffer with detection results"""
        # Check if any target class is detected
        target_detected = any(cls in self.target_classes for cls in detected_classes)
        self.prediction_buffer.append(target_detected)
    
    def check_alert(self) -> bool:
        """
        Check if alert should be triggered
        Returns True if all last 5 predictions contain target emotions
        """
        if len(self.prediction_buffer) < self.buffer_size:
            return False
        
        return all(self.prediction_buffer)
    
    def get_buffer_status(self) -> dict:
        """Get current buffer status for debugging"""
        return {
            "buffer_length": len(self.prediction_buffer),
            "buffer_content": list(self.prediction_buffer),
            "consecutive_detections": sum(self.prediction_buffer),
            "alert_ready": self.check_alert()
        }
