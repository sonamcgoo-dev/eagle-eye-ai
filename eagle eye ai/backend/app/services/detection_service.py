"""
Detection service - Coordinates all detection and triggers events
"""
import asyncio
from typing import Dict, Optional
from datetime import datetime
from loguru import logger
import numpy as np

from app.core.database import async_session_maker
from app.models.database import Event, Camera
from app.services.ai_service import ai_service
from app.services.recording_service import recording_service
from app.api.websocket import send_event_notification


class DetectionService:
    """Coordinate detection across all cameras"""
    
    def __init__(self):
        self.is_running = False
        self.camera_configs: Dict[int, Dict] = {}
        self._task: Optional[asyncio.Task] = None
        self._event_cooldowns: Dict[int, datetime] = {}  # camera_id -> last event time
    
    async def start(self):
        """Start the detection service"""
        self.is_running = True
        self._task = asyncio.create_task(self._detection_loop())
        logger.info("Detection service started")
    
    async def stop(self):
        """Stop the detection service"""
        self.is_running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("Detection service stopped")
    
    def update_camera_config(self, camera_id: int, config: Dict):
        """Update detection configuration for a camera"""
        self.camera_configs[camera_id] = config
    
    async def _detection_loop(self):
        """Main detection loop"""
        from app.services.video_service import video_service
        
        while self.is_running:
            try:
                # Get frames from all cameras
                frames = video_service.get_all_frames()
                
                # Process each camera
                for camera_id, frame in frames.items():
                    if camera_id in self.camera_configs:
                        await self._process_frame(camera_id, frame)
                
                # Small delay to prevent CPU hogging
                await asyncio.sleep(0.1)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Detection loop error: {e}")
                await asyncio.sleep(1.0)
    
    async def _process_frame(self, camera_id: int, frame: np.ndarray):
        """Process a frame for a camera"""
        config = self.camera_configs.get(camera_id, {})
        
        # Check cooldown
        if self._is_on_cooldown(camera_id):
            return
        
        # Process with AI
        results = ai_service.process_frame(
            camera_id,
            frame,
            detect_faces=config.get("face_detection", True),
            detect_motion=config.get("motion_detection", True),
            detect_objects=config.get("object_detection", True),
        )
        
        # Check for events
        events_to_create = []
        
        # Motion event
        if results["motion"] and config.get("motion_detection", True):
            events_to_create.append({
                "type": "motion",
                "severity": self._calculate_motion_severity(results["motion_regions"]),
                "metadata": {
                    "regions": results["motion_regions"],
                },
            })
        
        # Face events
        for face in results["faces"]:
            if face.get("best_match"):
                events_to_create.append({
                    "type": "face",
                    "severity": "high" if face["best_match"]["confidence"] > 0.8 else "medium",
                    "metadata": {
                        "face_id": face["best_match"]["face_id"],
                        "confidence": face["best_match"]["confidence"],
                        "location": face["location"],
                    },
                })
            else:
                events_to_create.append({
                    "type": "face",
                    "severity": "low",
                    "metadata": {
                        "unknown": True,
                        "location": face["location"],
                    },
                })
        
        # Object events
        for obj in results["objects"]:
            if obj["confidence"] > 0.7:
                events_to_create.append({
                    "type": "object",
                    "severity": "medium",
                    "metadata": {
                        "class": obj["class"],
                        "class_id": obj["class_id"],
                        "confidence": obj["confidence"],
                        "bbox": obj["bbox"],
                    },
                })
        
        # Create events
        for event_data in events_to_create:
            await self._create_event(camera_id, frame, event_data)
    
    def _is_on_cooldown(self, camera_id: int, cooldown_seconds: int = 5) -> bool:
        """Check if camera is on event cooldown"""
        if camera_id not in self._event_cooldowns:
            return False
        
        elapsed = (datetime.utcnow() - self._event_cooldowns[camera_id]).total_seconds()
        return elapsed < cooldown_seconds
    
    def _set_cooldown(self, camera_id: int):
        """Set event cooldown for camera"""
        self._event_cooldowns[camera_id] = datetime.utcnow()
    
    def _calculate_motion_severity(self, regions: list) -> str:
        """Calculate motion severity based on regions"""
        if not regions:
            return "low"
        
        total_area = sum(r.get("area", 0) for r in regions)
        
        if total_area > 50000:
            return "high"
        elif total_area > 10000:
            return "medium"
        else:
            return "low"
    
    async def _create_event(self, camera_id: int, frame: np.ndarray, event_data: Dict):
        """Create an event in the database"""
        # Set cooldown
        self._set_cooldown(camera_id)
        
        # Save event snapshot
        snapshot_path = await self._save_snapshot(camera_id, frame, event_data["type"])
        
        # Create database record
        async with async_session_maker() as session:
            event = Event(
                camera_id=camera_id,
                event_type=event_data["type"],
                severity=event_data["severity"],
                metadata=event_data["metadata"],
                snapshot_path=snapshot_path,
                confidence=event_data.get("confidence", 1.0),
            )
            session.add(event)
            await session.commit()
            await session.refresh(event)
        
        # Record event clip
        try:
            clip_path = await recording_service.record_event(
                camera_id,
                event_data["type"],
                duration_seconds=15,
            )
            # Update event with clip path
            async with async_session_maker() as session:
                event.metadata["clip_path"] = clip_path
                await session.commit()
        except Exception as e:
            logger.error(f"Failed to record event clip: {e}")
        
        # Send WebSocket notification
        await send_event_notification({
            "id": event.id,
            "camera_id": camera_id,
            "type": event_data["type"],
            "severity": event_data["severity"],
            "timestamp": event.timestamp.isoformat(),
        })
        
        # Trigger AI analysis for high severity events
        if event_data["severity"] in ["high", "critical"]:
            await self._analyze_event_with_ai(event)
        
        logger.info(f"Event created: {event_data['type']} on camera {camera_id}")
    
    async def _save_snapshot(
        self,
        camera_id: int,
        frame: np.ndarray,
        event_type: str,
    ) -> str:
        """Save event snapshot"""
        import cv2
        from pathlib import Path
        
        snapshot_dir = settings.storage_path / "snapshots" / str(camera_id)
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        snapshot_path = snapshot_dir / f"{event_type}_{timestamp}.jpg"
        
        cv2.imwrite(str(snapshot_path), frame)
        
        return str(snapshot_path)
    
    async def _analyze_event_with_ai(self, event: Event):
        """Use AI agent to analyze significant events"""
        from app.agents.event_analyzer import analyze_event
        
        try:
            analysis = await analyze_event(event)
            async with async_session_maker() as session:
                event.ai_analysis = analysis
                event.processed = True
                event.processed_at = datetime.utcnow()
                await session.commit()
        except Exception as e:
            logger.error(f"AI event analysis failed: {e}")


# Global instance
detection_service = DetectionService()
