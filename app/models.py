import torch
from ultralytics import YOLO
import logging

class ModelManager:
    def __init__(self, model_path: str, device: str = "cpu"):
        self.device = device
        self.model_path = model_path
        self.model = None
        self.logger = logging.getLogger(__name__)
    
    def load_model(self):
        """Load YOLO11n model optimized for CPU inference"""
        try:
            self.model = YOLO(self.model_path)
            
            # Optimize for CPU inference
            if self.device == "cpu":
                self.model.model.to("cpu")
                # Enable optimizations
                torch.set_num_threads(4)  # Adjust based on your CPU cores
            
            self.logger.info(f"Model loaded successfully on {self.device}")
            
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            raise
    
    def predict(self, frames):
        """Run inference on frames"""
        if self.model is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        # Run inference with CPU optimization
        results = self.model(
            frames,
            imgsz=640,
            conf=0.5,  # Confidence threshold
            device=self.device,
            verbose=False
        )
        
        return results
