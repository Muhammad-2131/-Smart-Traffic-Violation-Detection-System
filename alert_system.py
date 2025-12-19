"""
Alert system for violation notifications
"""
import time
from datetime import datetime, timedelta
from typing import Dict
from config import ALERT_ENABLED, ALERT_COOLDOWN_SECONDS


class AlertSystem:
    """Manages alerts for traffic violations"""
    
    def __init__(self):
        """Initialize alert system"""
        self.enabled = ALERT_ENABLED
        self.last_alert_times = {}  # Track last alert time per violation type
        self.cooldown = ALERT_COOLDOWN_SECONDS
        self.violation_count = {
            'no_helmet': 0,
            'no_seatbelt': 0,
            'lane_crossing': 0
        }
    
    def trigger_alert(self, violation: Dict) -> bool:
        """
        Trigger alert for a violation
        
        Args:
            violation: Violation dictionary
            
        Returns:
            True if alert was triggered, False if in cooldown
        """
        if not self.enabled:
            return False
        
        violation_type = violation.get('type')
        current_time = time.time()
        
        # Check cooldown
        if violation_type in self.last_alert_times:
            time_since_last = current_time - self.last_alert_times[violation_type]
            if time_since_last < self.cooldown:
                return False  # Still in cooldown
        
        # Update last alert time
        self.last_alert_times[violation_type] = current_time
        self.violation_count[violation_type] += 1
        
        # Generate alert message
        self._display_alert(violation)
        
        return True
    
    def _display_alert(self, violation: Dict):
        """
        Display alert message
        
        Args:
            violation: Violation dictionary
        """
        violation_type = violation.get('type', 'unknown')
        vehicle_type = violation.get('vehicle_type', 'vehicle')
        confidence = violation.get('confidence', 0.0)
        description = violation.get('description', 'Violation detected')
        
        # Format alert message
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = f"""
        ===== TRAFFIC VIOLATION ALERT =====
        
        Type: {violation_type.replace('_', ' ').title()}
        Vehicle: {vehicle_type.title()}
        Confidence: {confidence:.2%}
        Time: {timestamp}
        
        {description}
        
        Total {violation_type} violations today: {self.violation_count[violation_type]}
        """
        
        print(message)
        print("=" * 60)
        
        # In production, you could:
        # - Send email/SMS notification
        # - Play sound alert
        # - Send to monitoring dashboard
        # - Trigger external systems
    
    def get_statistics(self) -> Dict:
        """Get alert statistics"""
        return {
            'total_alerts': sum(self.violation_count.values()),
            'by_type': self.violation_count.copy(),
            'enabled': self.enabled
        }

