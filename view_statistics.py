"""
Utility script to view database statistics and violation records
"""
from database import DatabaseManager
from datetime import datetime, timedelta


def print_statistics():
    """Print database statistics"""
    db = DatabaseManager()
    
    print("="*60)
    print("TRAFFIC VIOLATION DATABASE STATISTICS")
    print("="*60)
    
    stats = db.get_statistics()
    
    print(f"\n📊 Overall Statistics:")
    print(f"   Total Violations: {stats['total']}")
    print(f"   No Helmet Violations: {stats['no_helmet']}")
    print(f"   No Seatbelt Violations: {stats['no_seatbelt']}")
    print(f"   Lane Crossing Violations: {stats['lane_crossing']}")
    
    # Recent violations
    print(f"\n📋 Recent Violations (Last 10):")
    recent = db.get_violations(limit=10)
    
    if recent:
        for v in recent:
            print(f"\n   ID: {v.id}")
            print(f"   Type: {v.violation_type}")
            print(f"   Time: {v.timestamp}")
            print(f"   Vehicle: {v.vehicle_type or 'N/A'}")
            print(f"   Confidence: {v.confidence:.2%}")
            if v.image_path:
                print(f"   Image: {v.image_path}")
    else:
        print("   No violations recorded yet.")
    
    # Today's violations
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_violations = db.get_violations(start_date=today_start)
    
    print(f"\n📅 Today's Violations: {len(today_violations)}")
    
    db.close()


if __name__ == "__main__":
    print_statistics()

