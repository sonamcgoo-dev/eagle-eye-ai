"""
Database models - Optimized for AI Eagle Eye
"""

from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Camera(Base):
    """Camera configuration"""

    __tablename__ = "cameras"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    source = Column(String(512), nullable=False)
    source_type = Column(String(50), default="webcam")
    enabled = Column(Boolean, default=True)

    # Detection settings
    motion_detection = Column(Boolean, default=True)
    license_plate_detection = Column(Boolean, default=True)
    face_detection = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "source": self.source,
            "source_type": self.source_type,
            "enabled": self.enabled,
        }


class Event(Base):
    """Detected events"""

    __tablename__ = "events"

    id = Column(Integer, primary_key=True)
    camera_id = Column(Integer, ForeignKey("cameras.id"))

    event_type = Column(String(50))  # motion, plate, face
    severity = Column(String(20), default="low")

    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    snapshot_path = Column(String(1024))

    # Detection data
    confidence = Column(Float)
    detection_data = Column(JSON, default=dict)  # Renamed from metadata

    # Alert status
    email_sent = Column(Boolean, default=False)
    sms_sent = Column(Boolean, default=False)
    reviewed = Column(Boolean, default=False)

    camera = relationship("Camera")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "camera_id": self.camera_id,
            "event_type": self.event_type,
            "severity": self.severity,
            "timestamp": self.timestamp.isoformat(),
            "confidence": self.confidence,
            "detection_data": self.detection_data,
            "email_sent": self.email_sent,
        }


class PlateMatch(Base):
    """License plate tracking"""

    __tablename__ = "plate_matches"

    id = Column(Integer, primary_key=True)
    plate_text = Column(String(50), nullable=False, index=True)
    camera_id = Column(Integer)

    first_seen = Column(DateTime, default=datetime.utcnow, index=True)
    last_seen = Column(DateTime, default=datetime.utcnow)
    match_count = Column(Integer, default=1)

    is_watched = Column(Boolean, default=False)
    notes = Column(String(512), nullable=True)


class FaceMatch(Base):
    """Face tracking"""

    __tablename__ = "face_matches"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    embedding_hash = Column(String(64), index=True)

    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    match_count = Column(Integer, default=1)


class SystemStats(Base):
    """System statistics"""

    __tablename__ = "system_stats"

    id = Column(Integer, primary_key=True)
    stat_key = Column(String(100), unique=True)
    stat_value = Column(JSON)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
