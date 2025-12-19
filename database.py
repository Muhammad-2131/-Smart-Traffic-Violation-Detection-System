"""
Database module for storing traffic violations
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Text
try:
    from sqlalchemy.orm import declarative_base, sessionmaker
except ImportError:
    # Fallback for older SQLAlchemy versions
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from config import DATABASE_URL

Base = declarative_base()


class Violation(Base):
    """Database model for traffic violations"""
    __tablename__ = 'violations'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    violation_type = Column(String(50), nullable=False)  # 'no_helmet', 'no_seatbelt', 'lane_crossing'
    timestamp = Column(DateTime, default=datetime.now, nullable=False)
    confidence = Column(Float, nullable=False)
    vehicle_type = Column(String(50))  # 'motorcycle', 'car', 'truck', etc.
    image_path = Column(String(500))  # Path to evidence image
    video_path = Column(String(500))  # Path to evidence video
    location = Column(String(200))  # Optional: GPS coordinates or location name
    license_plate = Column(String(50))  # Optional: Detected license plate
    additional_info = Column(Text)  # JSON string for additional metadata
    
    def __repr__(self):
        return f"<Violation(id={self.id}, type={self.violation_type}, time={self.timestamp})>"


class DatabaseManager:
    """Manages database operations for violations"""
    
    def __init__(self):
        self.engine = create_engine(DATABASE_URL, echo=False)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def add_violation(self, violation_type, confidence, vehicle_type=None, 
                     image_path=None, video_path=None, location=None, 
                     license_plate=None, additional_info=None):
        """Add a new violation record to the database"""
        violation = Violation(
            violation_type=violation_type,
            confidence=confidence,
            vehicle_type=vehicle_type,
            image_path=image_path,
            video_path=video_path,
            location=location,
            license_plate=license_plate,
            additional_info=additional_info,
            timestamp=datetime.now()
        )
        self.session.add(violation)
        self.session.commit()
        return violation.id
    
    def get_violations(self, violation_type=None, start_date=None, end_date=None, limit=100):
        """Retrieve violations with optional filters"""
        query = self.session.query(Violation)
        
        if violation_type:
            query = query.filter(Violation.violation_type == violation_type)
        if start_date:
            query = query.filter(Violation.timestamp >= start_date)
        if end_date:
            query = query.filter(Violation.timestamp <= end_date)
        
        return query.order_by(Violation.timestamp.desc()).limit(limit).all()
    
    def get_statistics(self):
        """Get violation statistics"""
        total = self.session.query(Violation).count()
        no_helmet = self.session.query(Violation).filter(
            Violation.violation_type == 'no_helmet'
        ).count()
        no_seatbelt = self.session.query(Violation).filter(
            Violation.violation_type == 'no_seatbelt'
        ).count()
        lane_crossing = self.session.query(Violation).filter(
            Violation.violation_type == 'lane_crossing'
        ).count()
        
        return {
            'total': total,
            'no_helmet': no_helmet,
            'no_seatbelt': no_seatbelt,
            'lane_crossing': lane_crossing
        }
    
    def close(self):
        """Close database session"""
        self.session.close()

