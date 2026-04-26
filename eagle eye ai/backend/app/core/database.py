"""
AI Eagle Eye - Optimized Database
Lightweight, efficient SQLite operations
"""

from datetime import datetime

from app.core.config import settings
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
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Camera(Base):
    """Camera configuration - Simplified"""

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
        """Convert to dict"""
        return {
            "id": self.id,
            "name": self.name,
            "source": self.source,
            "source_type": self.source_type,
            "enabled": self.enabled,
        }


class Event(Base):
    """Detected events - Lightweight"""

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
        """Convert to dict"""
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
    """License plate tracking - Optimized"""

    __tablename__ = "plate_matches"

    id = Column(Integer, primary_key=True)
    plate_text = Column(String(50), nullable=False, index=True)
    camera_id = Column(Integer)

    first_seen = Column(DateTime, default=datetime.utcnow, index=True)
    last_seen = Column(DateTime, default=datetime.utcnow)
    match_count = Column(Integer, default=1)

    is_watched = Column(Boolean, default=False)  # Flagged plate
    notes = Column(String(512), nullable=True)


class FaceMatch(Base):
    """Face tracking - Simple"""

    __tablename__ = "face_matches"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    embedding_hash = Column(String(64), index=True)  # Store hash, not full embedding

    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    match_count = Column(Integer, default=1)


class SystemStats(Base):
    """System statistics - For dashboard"""

    __tablename__ = "system_stats"

    id = Column(Integer, primary_key=True)
    stat_key = Column(String(100), unique=True)
    stat_value = Column(JSON)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DatabaseManager:
    """Database manager - Optimized"""

    def __init__(self):
        self.engine = None
        self.session_maker = None
        self._initialized = False

    async def initialize(self):
        """Initialize database"""
        try:
            # Create engine
            self.engine = create_async_engine(
                settings.database_url,
                echo=settings.debug,
                pool_pre_ping=True,  # Check connections
            )

            self.session_maker = async_sessionmaker(
                self.engine,
                class_=AsyncSession,
                expire_on_commit=False,
            )

            # Create tables
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

            # Initialize stats
            await self._init_stats()

            self._initialized = True

        except Exception as e:
            from loguru import logger

            logger.error(f"Database init failed: {e}")
            raise

    async def _init_stats(self):
        """Initialize system stats"""
        async with self.session_maker() as session:
            stats = [
                ("total_events", 0),
                ("total_plates", 0),
                ("total_faces", 0),
                ("storage_used_gb", 0),
            ]

            for key, value in stats:
                session.add(SystemStats(stat_key=key, stat_value=value))

            await session.commit()

    async def get_session(self) -> AsyncSession:
        """Get database session"""
        if not self._initialized:
            await self.initialize()
        return self.session_maker()

    async def get_stats(self) -> dict:
        """Get system stats"""
        async with self.session_maker() as session:
            from sqlalchemy import select

            result = await session.execute(select(SystemStats))
            stats = result.scalars().all()

            return {s.stat_key: s.stat_value for s in stats}

    async def update_stats(self, key: str, value: any):
        """Update stat"""
        async with self.session_maker() as session:
            from sqlalchemy import select

            result = await session.execute(
                select(SystemStats).where(SystemStats.stat_key == key)
            )
            stat = result.scalar_one_or_none()

            if stat:
                stat.stat_value = value
                stat.updated_at = datetime.utcnow()
            else:
                session.add(SystemStats(stat_key=key, stat_value=value))

            await session.commit()

    async def cleanup_old_events(self, days: int = 7):
        """Delete old events"""
        async with self.session_maker() as session:
            from datetime import timedelta

            from sqlalchemy import delete

            cutoff = datetime.utcnow() - timedelta(days=days)

            await session.execute(delete(Event).where(Event.timestamp < cutoff))

            await session.commit()

    async def close(self):
        """Close database"""
        if self.engine:
            await self.engine.dispose()


# Global instance
db_manager = DatabaseManager()


# Convenience functions
async def get_db() -> AsyncSession:
    """Get database session"""
    async with db_manager.session_maker() as session:
        try:
            yield session
            await session.commit()
        except:
            await session.rollback()
            raise
