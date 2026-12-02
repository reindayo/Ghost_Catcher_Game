import cv2
import numpy as np
from typing import Optional, Tuple

class CameraHandler:
    def __init__(self, camera_id: int = 0, width: int = 640, height: int = 480):
        self.camera_id = camera_id
        self.width = width
        self.height = height
        self.cap: Optional[cv2.VideoCapture] = None
        
    def initialize(self) -> bool:
        self.cap = cv2.VideoCapture(self.camera_id)
        if not self.cap.isOpened():
            return False
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        return True
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        if self.cap is None:
            return False, None
        
        success, frame = self.cap.read()
        if not success:
            return False, None
        
        frame = cv2.flip(frame, 1)
        return True, frame
    
    def release(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None
