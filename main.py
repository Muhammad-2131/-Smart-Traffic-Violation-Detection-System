"""
Main application for Smart Traffic Violation Detection System

Pipeline:
Camera Feed → Frame Extraction → Object Detection (YOLO) → 
Violation Logic → Evidence Capture → Alert / Database Entry
"""
import cv2
import time
from datetime import datetime
from camera_handler import CameraHandler
from yolo_detector import YOLODetector
from violation_detector import ViolationDetector
from evidence_capture import EvidenceCapture
from alert_system import AlertSystem
from database import DatabaseManager
from config import PROCESS_EVERY_N_FRAMES


class TrafficViolationSystem:
    """Main system orchestrator"""
    
    def __init__(self):
        """Initialize all system components"""
        print("Initializing Smart Traffic Violation Detection System...")
        
        # Initialize components
        self.camera = CameraHandler()
        self.yolo = YOLODetector()
        self.violation_detector = ViolationDetector()
        self.evidence = EvidenceCapture()
        self.alert = AlertSystem()
        self.database = DatabaseManager()
        
        # System state
        self.running = False
        self.frame_count = 0
        self.violations_detected = 0
        
    def initialize(self) -> bool:
        """
        Initialize all system components
        
        Returns:
            True if all components initialized successfully
        """
        print("\n" + "="*60)
        print("Initializing System Components...")
        print("="*60)
        
        # Initialize camera
        if not self.camera.initialize():
            print("[ERROR] Failed to initialize camera")
            return False
        print("[OK] Camera initialized")
        
        # Load YOLO model
        if not self.yolo.load_model():
            print("[ERROR] Failed to load YOLO model")
            return False
        print("[OK] YOLO model loaded")
        
        print("[OK] Violation detector ready")
        print("[OK] Evidence capture system ready")
        print("[OK] Alert system ready")
        print("[OK] Database ready")
        
        print("\n" + "="*60)
        print("System Initialization Complete!")
        print("="*60 + "\n")
        
        return True
    
    def process_frame(self, frame):
        """
        Process a single frame through the pipeline
        
        Args:
            frame: Input frame
        """
        # Validate frame
        if frame is None or frame.size == 0:
            return frame
        
        # Step 1: Object Detection (YOLO) - Real-time detection
        detections = self.yolo.detect(frame)
        
        # Count persons detected (for real-world monitoring)
        persons_detected = [d for d in detections if d.get('class_id') == 0]
        if persons_detected:
            print(f"[DETECTION] {len(persons_detected)} person(s) detected in frame {self.frame_count}")
        
        # Step 2: Violation Detection
        violations = self.violation_detector.detect_all_violations(detections, frame)
        
        # Step 3: Process violations
        if violations:
            for violation in violations:
                self._handle_violation(frame, violation)
        
        # Step 4: Draw visualizations
        frame = self._draw_visualizations(frame, detections, violations)
        
        return frame
    
    def _handle_violation(self, frame, violation):
        """
        Handle a detected violation
        
        Args:
            frame: Current frame
            violation: Violation dictionary
        """
        self.violations_detected += 1
        
        print(f"\n[VIOLATION] Violation Detected: {violation['type']}")
        print(f"   Confidence: {violation['confidence']:.2%}")
        print(f"   Vehicle: {violation.get('vehicle_type', 'unknown')}")
        
        # Step 1: Capture evidence
        evidence = self.evidence.save_violation_evidence(frame, violation)
        
        # Step 2: Trigger alert
        self.alert.trigger_alert(violation)
        
        # Step 3: Save to database
        violation_id = self.database.add_violation(
            violation_type=violation['type'],
            confidence=violation['confidence'],
            vehicle_type=violation.get('vehicle_type'),
            image_path=evidence.get('image_path'),
            video_path=evidence.get('video_path'),
            additional_info=str(violation)
        )
        
        print(f"   [OK] Evidence saved (ID: {violation_id})")
        
        # Start video recording for next violation
        self.evidence.start_video_recording(frame)
    
    def _draw_visualizations(self, frame, detections, violations):
        """
        Draw visualizations on frame
        
        Args:
            frame: Input frame
            detections: List of detections
            violations: List of violations
            
        Returns:
            Frame with visualizations
        """
        # Draw detections
        frame = self.yolo.draw_detections(frame, detections)
        
        # Draw violation bounding boxes (red)
        for violation in violations:
            x1, y1, x2, y2 = violation['bbox']
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
            
            # Draw violation label
            label = violation['type'].replace('_', ' ').title()
            cv2.putText(frame, f"VIOLATION: {label}", (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Draw statistics (pass detections to avoid re-detection)
        self._draw_statistics(frame, detections)
        
        return frame
    
    def _draw_statistics(self, frame, detections=None):
        """Draw system statistics on frame"""
        stats = self.alert.get_statistics()
        
        # Use provided detections or get current count
        if detections is None:
            detections = []
        persons_count = len([d for d in detections if d.get('class_id') == 0])
        vehicles_count = len([d for d in detections if d.get('class_id') in [2, 3, 5, 7]])
        
        # Background for text
        cv2.rectangle(frame, (10, 10), (400, 150), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (400, 150), (255, 255, 255), 2)
        
        # Draw text
        y_offset = 30
        cv2.putText(frame, "REAL-TIME TRAFFIC MONITORING", (20, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        y_offset += 25
        cv2.putText(frame, f"Frame: {self.frame_count} | Persons: {persons_count} | Vehicles: {vehicles_count}", 
                   (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        y_offset += 20
        cv2.putText(frame, f"Violations Detected: {self.violations_detected}", (20, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
        
        y_offset += 20
        cv2.putText(frame, f"Total Alerts: {stats['total_alerts']}", (20, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        y_offset += 20
        cv2.putText(frame, "LIVE WEBCAM FEED - Press 'q' to quit", (20, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    
    def run(self):
        """Run the main detection loop"""
        if not self.initialize():
            print("[ERROR] System initialization failed. Exiting...")
            return
        
        self.running = True
        print("\n[STARTING] Starting Traffic Violation Detection System...")
        print("Press 'q' to quit\n")
        
        try:
            while self.running:
                # Read frame from camera
                ret, frame = self.camera.read_frame()
                
                if not ret:
                    print("[WARNING] Failed to read frame. Exiting...")
                    break
                
                self.frame_count += 1
                
                # Process frame (every Nth frame based on config)
                if self.frame_count % PROCESS_EVERY_N_FRAMES == 0:
                    frame = self.process_frame(frame)
                
                # Add frame to recording if active
                if self.evidence.recording:
                    self.evidence.add_frame_to_recording(frame)
                
                # Display frame
                cv2.imshow('Smart Traffic Violation Detection', frame)
                
                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\n[STOPPING] Stopping system...")
                    self.running = False
                    break
                
        except KeyboardInterrupt:
            print("\n[STOPPING] Interrupted by user")
        except Exception as e:
            print(f"\n[ERROR] Error during execution: {e}")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Shutdown system and cleanup resources"""
        print("\n" + "="*60)
        print("Shutting down system...")
        print("="*60)
        
        # Stop video recording if active
        if self.evidence.recording:
            self.evidence.stop_video_recording()
        
        # Release camera
        self.camera.release()
        
        # Close database
        self.database.close()
        
        # Close OpenCV windows
        cv2.destroyAllWindows()
        
        # Print final statistics
        print("\n[STATISTICS] Final Statistics:")
        print(f"   Total frames processed: {self.frame_count}")
        print(f"   Total violations detected: {self.violations_detected}")
        
        db_stats = self.database.get_statistics()
        print(f"\n[DATABASE] Database Statistics:")
        print(f"   Total violations in DB: {db_stats['total']}")
        print(f"   No Helmet: {db_stats['no_helmet']}")
        print(f"   No Seatbelt: {db_stats['no_seatbelt']}")
        print(f"   Lane Crossing: {db_stats['lane_crossing']}")
        
        print("\n[OK] System shutdown complete")


def main():
    """Main entry point"""
    system = TrafficViolationSystem()
    system.run()


if __name__ == "__main__":
    main()

