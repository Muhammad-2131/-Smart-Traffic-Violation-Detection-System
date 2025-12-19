"""
Evidence capture module for saving violation images and videos
"""
import cv2
import numpy as np
import os
from datetime import datetime
from typing import Optional
from config import (
    EVIDENCE_DIR, VIOLATION_IMAGES_DIR, VIOLATION_VIDEOS_DIR,
    SAVE_VIDEO_ON_VIOLATION, VIDEO_DURATION_SECONDS, FPS
)


class EvidenceCapture:
    """Handles evidence capture for violations"""
    
    def __init__(self):
        """Initialize evidence capture system"""
        self._create_directories()
        self.video_writer = None
        self.video_frames = []
        self.recording = False
        self.recording_start_time = None
        
    def _create_directories(self):
        """Create necessary directories for evidence storage"""
        os.makedirs(EVIDENCE_DIR, exist_ok=True)
        os.makedirs(VIOLATION_IMAGES_DIR, exist_ok=True)
        os.makedirs(VIOLATION_VIDEOS_DIR, exist_ok=True)
    
    def save_violation_image(self, frame: np.ndarray, violation_type: str, 
                            bbox: list = None) -> str:
        """
        Save violation image
        
        Args:
            frame: Frame containing violation
            violation_type: Type of violation
            bbox: Optional bounding box to highlight
            
        Returns:
            Path to saved image
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{violation_type}_{timestamp}.jpg"
        filepath = os.path.join(VIOLATION_IMAGES_DIR, filename)
        
        # Draw bounding box if provided
        frame_copy = frame.copy()
        if bbox:
            x1, y1, x2, y2 = bbox
            cv2.rectangle(frame_copy, (x1, y1), (x2, y2), (0, 0, 255), 3)
            
            # Add violation label
            label = violation_type.replace('_', ' ').title()
            cv2.putText(frame_copy, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Save image
        cv2.imwrite(filepath, frame_copy)
        return filepath
    
    def start_video_recording(self, frame: np.ndarray):
        """Start recording video for violation"""
        if not SAVE_VIDEO_ON_VIOLATION:
            return
        
        self.recording = True
        self.recording_start_time = datetime.now()
        self.video_frames = [frame.copy()]
    
    def add_frame_to_recording(self, frame: np.ndarray):
        """Add frame to current recording"""
        if self.recording:
            self.video_frames.append(frame.copy())
            
            # Check if recording duration exceeded
            elapsed = (datetime.now() - self.recording_start_time).total_seconds()
            if elapsed >= VIDEO_DURATION_SECONDS:
                self.stop_video_recording()
    
    def stop_video_recording(self) -> Optional[str]:
        """
        Stop recording and save video
        
        Returns:
            Path to saved video or None
        """
        if not self.recording or len(self.video_frames) == 0:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"violation_{timestamp}.mp4"
        filepath = os.path.join(VIOLATION_VIDEOS_DIR, filename)
        
        if len(self.video_frames) > 0:
            # Get frame dimensions
            h, w = self.video_frames[0].shape[:2]
            
            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(filepath, fourcc, FPS, (w, h))
            
            # Write frames
            for frame in self.video_frames:
                out.write(frame)
            
            out.release()
        
        self.recording = False
        self.video_frames = []
        self.recording_start_time = None
        
        return filepath
    
    def save_violation_evidence(self, frame: np.ndarray, violation: dict) -> dict:
        """
        Save complete evidence for a violation (image + optional video)
        
        Args:
            frame: Frame containing violation
            violation: Violation dictionary
            
        Returns:
            Dictionary with image_path and video_path
        """
        evidence = {
            'image_path': None,
            'video_path': None
        }
        
        # Save image
        image_path = self.save_violation_image(
            frame, 
            violation['type'],
            violation.get('bbox')
        )
        evidence['image_path'] = image_path
        
        # Save video if recording
        if self.recording:
            video_path = self.stop_video_recording()
            evidence['video_path'] = video_path
        
        return evidence

