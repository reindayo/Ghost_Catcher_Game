"""Camera service for capturing and processing webcam frames.

This module provides camera initialization, frame capture, and proper resource cleanup.
Implements horizontal mirroring for natural user interaction.
"""

import cv2
import numpy as np
from typing import Optional, Tuple


class CameraService:
    """Manages webcam access and frame processing."""
    
    def __init__(self, camera_id: int = 0, width: int = 640, height: int = 480):
        """Initialize camera service.
        
        Args:
            camera_id: Index of the camera device (default 0)
            width: Desired camera capture width
            height: Desired camera capture height
        """
        self.camera_id = camera_id
        self.width = width
        self.height = height
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_initialized = False
        
    def initialize(self) -> bool:
        """Initialize camera capture.
        
        Returns:
            True if camera initialized successfully, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            
            if not self.cap.isOpened():
                print(f"Error: Could not open camera {self.camera_id}")
                return False
            
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            
            actual_width = self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            actual_height = self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            print(f"Camera initialized: {int(actual_width)}x{int(actual_height)}")
            
            self.is_initialized = True
            return True
            
        except Exception as e:
            print(f"Error initializing camera: {e}")
            return False
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Read and mirror a frame from the camera.
        
        Returns:
            Tuple of (success, mirrored_frame)
            - success: True if frame was read successfully
            - mirrored_frame: Horizontally flipped frame for natural display, or None if failed
        """
        if not self.is_initialized or self.cap is None:
            return False, None
        
        success, frame = self.cap.read()
        
        if not success or frame is None:
            return False, None
        
        mirrored_frame = cv2.flip(frame, 1)
        return True, mirrored_frame
    
    def release(self):
        """Release camera resources."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
            self.is_initialized = False
            print("Camera released")
