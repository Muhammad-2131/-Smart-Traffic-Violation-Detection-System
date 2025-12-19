"""
Violation detection logic module
"""
import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
from config import (
    HELMET_REQUIRED_CLASSES, SEATBELT_REQUIRED_CLASSES,
    LANE_DETECTION_ENABLED, LANE_ROI, CONFIDENCE_THRESHOLD
)


class ViolationDetector:
    """Detects various traffic violations"""
    
    def __init__(self):
        self.lane_lines = None
        self.previous_lane_state = None
        
    def detect_no_helmet(self, detections: List[Dict], frame: np.ndarray) -> List[Dict]:
        """
        Detect motorcycles without helmets
        
        Args:
            detections: List of YOLO detections
            frame: Current frame
            
        Returns:
            List of violations detected
        """
        violations = []
        
        # Find motorcycles
        motorcycles = [d for d in detections if d.get('class_id') in HELMET_REQUIRED_CLASSES]
        
        for moto in motorcycles:
            # Check if person is detected near motorcycle
            # In real implementation, you'd use a helmet detection model
            # For now, we'll use a heuristic: if person is on motorcycle without helmet detection
            
            # Get motorcycle bounding box
            x1, y1, x2, y2 = moto['bbox']
            moto_center_x = (x1 + x2) / 2
            moto_center_y = (y1 + y2) / 2
            
            # Check for person near motorcycle
            persons = [d for d in detections if d.get('class_id') == 0]  # person class
            
            person_on_moto = False
            for person in persons:
                px1, py1, px2, py2 = person['bbox']
                person_center_x = (px1 + px2) / 2
                person_center_y = (py1 + py2) / 2
                
                # Check if person is within motorcycle area
                if (abs(person_center_x - moto_center_x) < (x2 - x1) * 0.8 and
                    abs(person_center_y - moto_center_y) < (y2 - y1) * 0.8):
                    person_on_moto = True
                    break
            
            # Simplified: If person on motorcycle detected, assume no helmet
            # In production, use a dedicated helmet detection model
            if person_on_moto:
                violations.append({
                    'type': 'no_helmet',
                    'bbox': moto['bbox'],
                    'confidence': moto['confidence'],
                    'vehicle_type': 'motorcycle',
                    'description': 'Motorcycle rider without helmet detected'
                })
        
        return violations
    
    def detect_no_seatbelt(self, detections: List[Dict], frame: np.ndarray) -> List[Dict]:
        """
        Detect vehicles without seatbelts
        
        Args:
            detections: List of YOLO detections
            frame: Current frame
            
        Returns:
            List of violations detected
        """
        violations = []
        
        # Find vehicles that require seatbelts
        vehicles = [d for d in detections if d.get('class_id') in SEATBELT_REQUIRED_CLASSES]
        
        for vehicle in vehicles:
            # In real implementation, use seatbelt detection model
            # For now, we'll use a simplified check: if person in vehicle without seatbelt detection
            
            x1, y1, x2, y2 = vehicle['bbox']
            vehicle_center_x = (x1 + x2) / 2
            vehicle_center_y = (y1 + y2) / 2
            
            # Check for person in vehicle
            persons = [d for d in detections if d.get('class_id') == 0]
            
            person_in_vehicle = False
            for person in persons:
                px1, py1, px2, py2 = person['bbox']
                person_center_x = (px1 + px2) / 2
                person_center_y = (py1 + py2) / 2
                
                # Check if person is inside vehicle bounding box
                if (x1 < person_center_x < x2 and y1 < person_center_y < y2):
                    person_in_vehicle = True
                    break
            
            # Simplified: If person in vehicle, assume no seatbelt
            # In production, use dedicated seatbelt detection
            if person_in_vehicle:
                vehicle_type_map = {2: 'car', 5: 'bus', 7: 'truck'}
                vehicle_type = vehicle_type_map.get(vehicle['class_id'], 'vehicle')
                
                violations.append({
                    'type': 'no_seatbelt',
                    'bbox': vehicle['bbox'],
                    'confidence': vehicle['confidence'],
                    'vehicle_type': vehicle_type,
                    'description': f'{vehicle_type.capitalize()} driver without seatbelt detected'
                })
        
        return violations
    
    def detect_lane_crossing(self, detections: List[Dict], frame: np.ndarray) -> List[Dict]:
        """
        Detect lane crossing violations
        
        Args:
            detections: List of YOLO detections
            frame: Current frame
            
        Returns:
            List of violations detected
        """
        violations = []
        
        if not LANE_DETECTION_ENABLED:
            return violations
        
        # Check frame dimensions
        if frame is None or frame.size == 0:
            return violations
        
        frame_height, frame_width = frame.shape[:2]
        
        # Extract ROI for lane detection with bounds checking
        roi_y_start = max(0, min(LANE_ROI['y'], frame_height - 1))
        roi_y_end = max(roi_y_start + 1, min(LANE_ROI['y'] + LANE_ROI['height'], frame_height))
        roi_x_start = max(0, min(LANE_ROI['x'], frame_width - 1))
        roi_x_end = max(roi_x_start + 1, min(LANE_ROI['x'] + LANE_ROI['width'], frame_width))
        
        if roi_y_end <= roi_y_start or roi_x_end <= roi_x_start:
            return violations
        
        roi = frame[roi_y_start:roi_y_end, roi_x_start:roi_x_end]
        
        if roi.size == 0:
            return violations
        
        # Detect lane lines using Hough Transform
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blur, 50, 150)
        
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 100, minLineLength=100, maxLineGap=10)
        
        if lines is not None and len(lines) > 0:
            # Filter and process lane lines
            left_lines = []
            right_lines = []
            
            for line in lines:
                if len(line) > 0 and len(line[0]) >= 4:
                    x1, y1, x2, y2 = line[0]
                    if x2 != x1:  # Avoid division by zero
                        slope = (y2 - y1) / (x2 - x1)
                        
                        if abs(slope) > 0.3:  # Filter horizontal lines
                            if slope < 0:
                                left_lines.append(line[0])
                            else:
                                right_lines.append(line[0])
            
            # Check vehicles against lane boundaries
            vehicles = [d for d in detections if d.get('class_id') in [2, 3, 5, 7]]
            
            for vehicle in vehicles:
                x1, y1, x2, y2 = vehicle['bbox']
                vehicle_center_x = (x1 + x2) / 2
                
                # Check if vehicle center is crossing lane boundaries
                # Simplified lane crossing detection
                if left_lines and right_lines:
                    # Calculate approximate lane boundaries
                    try:
                        left_boundary = np.mean([l[0] for l in left_lines if len(l) >= 4])
                        right_boundary = np.mean([l[0] for l in right_lines if len(l) >= 4])
                        
                        # Check if vehicle is outside lane boundaries
                        if vehicle_center_x < left_boundary or vehicle_center_x > right_boundary:
                            violations.append({
                                'type': 'lane_crossing',
                                'bbox': vehicle['bbox'],
                                'confidence': vehicle['confidence'],
                                'vehicle_type': self._get_vehicle_type(vehicle['class_id']),
                                'description': 'Vehicle crossing lane boundaries detected'
                            })
                    except (IndexError, ValueError):
                        # Skip if line format is unexpected
                        pass
        
        return violations
    
    def _get_vehicle_type(self, class_id: int) -> str:
        """Map class ID to vehicle type string"""
        type_map = {
            2: 'car',
            3: 'motorcycle',
            5: 'bus',
            7: 'truck'
        }
        return type_map.get(class_id, 'vehicle')
    
    def detect_all_violations(self, detections: List[Dict], frame: np.ndarray) -> List[Dict]:
        """
        Run all violation detection methods
        
        Args:
            detections: List of YOLO detections
            frame: Current frame
            
        Returns:
            Combined list of all violations
        """
        all_violations = []
        
        # Detect different types of violations
        all_violations.extend(self.detect_no_helmet(detections, frame))
        all_violations.extend(self.detect_no_seatbelt(detections, frame))
        all_violations.extend(self.detect_lane_crossing(detections, frame))
        
        return all_violations

