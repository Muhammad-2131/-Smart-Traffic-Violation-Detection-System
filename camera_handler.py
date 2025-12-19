"""
Camera feed handler and frame extraction module
"""
import cv2
import numpy as np
from typing import Optional, Tuple
from config import CAMERA_SOURCE, FRAME_WIDTH, FRAME_HEIGHT, FPS


class CameraHandler:
    """Handles camera feed and frame extraction"""
    
    def __init__(self, source=None):
        """
        Initialize camera handler
        
        Args:
            source: Camera source (0 for webcam, or path to video file)
        """
        self.source = source if source is not None else CAMERA_SOURCE
        self.cap = None
        self.is_video_file = isinstance(self.source, str)
        
    def initialize(self) -> bool:
        """
        Initialize camera/video capture
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(self.source)
            
            if not self.cap.isOpened():
                print(f"[ERROR] Could not open camera/video source: {self.source}")
                print("[INFO] Trying to use default camera (index 0)...")
                # Try default camera
                self.cap = cv2.VideoCapture(0)
                if not self.cap.isOpened():
                    print("[ERROR] No camera available. Please connect a webcam or use a video file.")
                    return False
            
            # Set camera properties for real-time webcam
            if not self.is_video_file:
                # Try to set resolution (may not work on all cameras)
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
                self.cap.set(cv2.CAP_PROP_FPS, FPS)
                # Enable auto-focus and auto-exposure for better real-world detection
                self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
                self.cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)
            
            # Test frame read
            ret, test_frame = self.cap.read()
            if not ret:
                print("[WARNING] Camera opened but cannot read frames")
                return False
            
            print(f"[OK] Camera initialized successfully: {self.source}")
            print(f"[INFO] Frame size: {test_frame.shape[1]}x{test_frame.shape[0]}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error initializing camera: {e}")
            return False
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a frame from the camera/video
        
        Returns:
            Tuple of (success, frame)
        """
        if self.cap is None:
            return False, None
        
        ret, frame = self.cap.read()
        
        if not ret:
            return False, None
        
        return True, frame
    
    def get_frame_info(self) -> dict:
        """
        Get current frame information
        
        Returns:
            Dictionary with frame properties
        """
        if self.cap is None:
            return {}
        
        return {
            'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': self.cap.get(cv2.CAP_PROP_FPS),
            'frame_count': int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'current_frame': int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
        }
    
    def release(self):
        """Release camera resources"""
        if self.cap is not None:
            self.cap.release()
            print("Camera released")

