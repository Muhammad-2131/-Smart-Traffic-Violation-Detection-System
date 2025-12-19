"""
Configuration file for Smart Traffic Violation Detection System
"""
import os

# Camera Configuration
CAMERA_SOURCE = 0  # 0 for default webcam, or path to video file
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS = 30

# Real-time Detection Settings
REAL_TIME_MODE = True  # Enable real-time webcam detection
DETECT_PERSONS = True  # Enable person detection
MIN_PERSON_CONFIDENCE = 0.25  # Lower threshold for better person detection in real-world

# YOLO Model Configuration
YOLO_MODEL_PATH = "yolov8n.pt"  # Will download automatically if not present
CONFIDENCE_THRESHOLD = 0.5
IOU_THRESHOLD = 0.45

# Detection Classes (COCO dataset classes)
CLASS_NAMES = {
    0: 'person',
    2: 'car',
    3: 'motorcycle',
    5: 'bus',
    7: 'truck'
}

# Violation Detection Settings
HELMET_REQUIRED_CLASSES = [3]  # Motorcycle
SEATBELT_REQUIRED_CLASSES = [2, 5, 7]  # Car, Bus, Truck
LANE_DETECTION_ENABLED = True

# Region of Interest (ROI) for lane detection
LANE_ROI = {
    'x': 0,
    'y': int(FRAME_HEIGHT * 0.5),
    'width': FRAME_WIDTH,
    'height': int(FRAME_HEIGHT * 0.5)
}

# Evidence Storage
EVIDENCE_DIR = "evidence"
VIOLATION_IMAGES_DIR = os.path.join(EVIDENCE_DIR, "images")
VIOLATION_VIDEOS_DIR = os.path.join(EVIDENCE_DIR, "videos")
EVIDENCE_RETENTION_DAYS = 30

# Database Configuration
DATABASE_URL = "sqlite:///traffic_violations.db"

# Alert Configuration
ALERT_ENABLED = True
ALERT_SOUND_FILE = None  # Path to sound file for alerts
ALERT_COOLDOWN_SECONDS = 5  # Minimum time between alerts for same violation type

# Processing Settings
PROCESS_EVERY_N_FRAMES = 1  # Process every frame (1) or every Nth frame
SAVE_VIDEO_ON_VIOLATION = True
VIDEO_DURATION_SECONDS = 10  # Duration of video to save after violation

