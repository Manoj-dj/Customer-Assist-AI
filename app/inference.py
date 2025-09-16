import cv2
import numpy as np
from collections import deque
from typing import List, Any

class InferenceEngine:
    def __init__(self, model_manager, target_classes: List[str] = None):
        self.model_manager = model_manager
        self.target_classes = [cls.lower() for cls in (target_classes or ["confusion", "frustration"])]
        self.buffer_size = 5
        self.prediction_buffer = deque(maxlen=self.buffer_size)
        self.alert_threshold = 3
    
    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        height, width = frame.shape[:2]
        scale = min(640/width, 640/height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        frame_resized = cv2.resize(frame, (new_width, new_height))
        
        letterbox_frame = np.zeros((640, 640, 3), dtype=np.uint8)
        x_offset = (640 - new_width) // 2
        y_offset = (640 - new_height) // 2
        letterbox_frame[y_offset:y_offset+new_height, 
                      x_offset:x_offset+new_width] = frame_resized
        
        return letterbox_frame
    
    def predict(self, frame: np.ndarray) -> Any:
        preprocessed_frame = self.preprocess(frame)
        results = self.model_manager.predict([preprocessed_frame])
        return results
    
    def update_pred_buffer(self, detected_classes: List[str]):
        # FIXED: Normalize case for comparison
        normalized_detected = [cls.lower() for cls in detected_classes]
        target_detected = any(cls in self.target_classes for cls in normalized_detected)
        self.prediction_buffer.append(target_detected)
        
        print(f"Buffer updated: {list(self.prediction_buffer)} (target detected: {target_detected})")
    
    def check_alert(self) -> bool:
        if len(self.prediction_buffer) < self.buffer_size:
            print(f"Buffer not full yet: {len(self.prediction_buffer)}/{self.buffer_size}")
            return False
        
        target_count = sum(self.prediction_buffer)
        alert_ready = target_count >= self.alert_threshold
        
        print(f"Alert check: {target_count}/{self.buffer_size} frames have target emotions (need {self.alert_threshold})")
        
        return alert_ready
    
    def get_buffer_status(self) -> dict:
        target_count = sum(self.prediction_buffer) if self.prediction_buffer else 0
        return {
            "buffer_length": len(self.prediction_buffer),
            "buffer_content": list(self.prediction_buffer),
            "target_detections": target_count,
            "alert_threshold": self.alert_threshold,
            "alert_ready": self.check_alert() if len(self.prediction_buffer) >= self.buffer_size else False
        }
