"""
Quick test script to verify system components
"""
import sys

def test_imports():
    """Test all imports"""
    print("Testing imports...")
    try:
        import cv2
        print("[OK] OpenCV imported")
        
        from ultralytics import YOLO
        print("[OK] Ultralytics imported")
        
        import numpy as np
        print("[OK] NumPy imported")
        
        from sqlalchemy import create_engine
        print("[OK] SQLAlchemy imported")
        
        from camera_handler import CameraHandler
        print("[OK] CameraHandler imported")
        
        from yolo_detector import YOLODetector
        print("[OK] YOLODetector imported")
        
        from violation_detector import ViolationDetector
        print("[OK] ViolationDetector imported")
        
        from evidence_capture import EvidenceCapture
        print("[OK] EvidenceCapture imported")
        
        from alert_system import AlertSystem
        print("[OK] AlertSystem imported")
        
        from database import DatabaseManager
        print("[OK] DatabaseManager imported")
        
        import config
        print("[OK] Config imported")
        
        print("\n[OK] All imports successful!")
        return True
        
    except ImportError as e:
        print(f"[ERROR] Import error: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return False

def test_camera():
    """Test camera initialization"""
    print("\nTesting camera...")
    try:
        from camera_handler import CameraHandler
        camera = CameraHandler()
        if camera.initialize():
            print("[OK] Camera initialized successfully")
            ret, frame = camera.read_frame()
            if ret:
                print(f"[OK] Frame captured: {frame.shape}")
            else:
                print("[WARNING] Camera opened but failed to read frame")
            camera.release()
            return True
        else:
            print("[WARNING] Camera initialization failed (this is OK if no camera is available)")
            return False
    except Exception as e:
        print(f"[WARNING] Camera test error: {e}")
        return False

def test_yolo():
    """Test YOLO model loading"""
    print("\nTesting YOLO model...")
    try:
        from yolo_detector import YOLODetector
        yolo = YOLODetector()
        if yolo.load_model():
            print("[OK] YOLO model loaded successfully")
            return True
        else:
            print("[ERROR] YOLO model failed to load")
            return False
    except Exception as e:
        print(f"[ERROR] YOLO test error: {e}")
        return False

def test_database():
    """Test database"""
    print("\nTesting database...")
    try:
        from database import DatabaseManager
        db = DatabaseManager()
        stats = db.get_statistics()
        print(f"[OK] Database connected. Current violations: {stats['total']}")
        db.close()
        return True
    except Exception as e:
        print(f"[ERROR] Database test error: {e}")
        return False

if __name__ == "__main__":
    print("="*60)
    print("SYSTEM COMPONENT TEST")
    print("="*60)
    
    all_ok = True
    
    # Test imports
    if not test_imports():
        all_ok = False
    
    # Test database
    if not test_database():
        all_ok = False
    
    # Test YOLO (this may take a moment to download model)
    if not test_yolo():
        all_ok = False
    
    # Test camera (optional)
    test_camera()
    
    print("\n" + "="*60)
    if all_ok:
        print("[OK] System is ready to run!")
        print("Run: python main.py")
    else:
        print("[WARNING] Some components have issues. Check errors above.")
    print("="*60)

