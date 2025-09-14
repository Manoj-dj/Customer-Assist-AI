import cv2
import asyncio
import logging
from typing import List
import numpy as np

class VideoCapture:
    def __init__(self, source: str, queue_size: int = 5):
        self.source = source
        self.cap = None
        self.queue_size = queue_size
        self.frame_queue: List[np.ndarray] = []
        self.running = False
        self.logger = logging.getLogger(__name__)
    
    async def start_capture(self):
        """Start asynchronous video capture from ESP32-CAM"""
        self.running = True
        self.cap = cv2.VideoCapture(self.source)
        
        # Configure capture properties
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.cap.set(cv2.CAP_PROP_FPS, 15)
        
        if not self.cap.isOpened():
            self.logger.error(f"Failed to open video source: {self.source}")
            return
        
        self.logger.info(f"Started video capture from {self.source}")
        
        while self.running:
            ret, frame = self.cap.read()
            
            if not ret:
                self.logger.warning("Failed to read frame, attempting reconnection...")
                await self._reconnect()
                await asyncio.sleep(0.5)
                continue
            
            # Maintain frame queue
            if len(self.frame_queue) >= self.queue_size:
                self.frame_queue.pop(0)
            
            self.frame_queue.append(frame)
            
            # Small delay to prevent overwhelming the CPU
            await asyncio.sleep(1/15)  # ~15 FPS
    
    async def _reconnect(self):
        """Attempt to reconnect to video source"""
        if self.cap:
            self.cap.release()
        
        await asyncio.sleep(2)  # Wait before reconnecting
        self.cap = cv2.VideoCapture(self.source)
    
    def get_latest_frames(self) -> List[np.ndarray]:
        """Get copy of current frame queue"""
        return self.frame_queue.copy()
    
    def stop(self):
        """Stop video capture"""
        self.running = False
        if self.cap:
            self.cap.release()
        self.logger.info("Video capture stopped")
