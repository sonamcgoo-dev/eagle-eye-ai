"""
Recording service - Manage video recording and storage
"""
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Optional, List
from loguru import logger
import asyncio
import threading
import queue

from app.core.config import settings
from app.models.database import Recording
from app.core.database import async_session_maker
from sqlalchemy import select


class SegmentRecorder:
    """Records video in segments"""
    
    def __init__(
        self,
        camera_id: int,
        output_path: Path,
        fps: int = 30,
        resolution: str = "1920x1080",
        segment_duration_minutes: int = 10,
    ):
        self.camera_id = camera_id
        self.output_path = output_path
        self.fps = fps
        self.width, self.height = map(int, resolution.split("x"))
        self.segment_duration = timedelta(minutes=segment_duration_minutes)
        
        self.writer: Optional[cv2.VideoWriter] = None
        self.is_recording = False
        self.current_segment_start: Optional[datetime] = None
        self.current_file: Optional[Path] = None
        self.frame_queue = queue.Queue(maxsize=100)
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
    
    def start(self):
        """Start recording"""
        if self.is_recording:
            return
        
        self.is_recording = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._recording_loop, daemon=True)
        self._thread.start()
        logger.info(f"Recording started for camera {self.camera_id}")
    
    def stop(self):
        """Stop recording"""
        self.is_recording = False
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5.0)
        if self.writer:
            self.writer.release()
        logger.info(f"Recording stopped for camera {self.camera_id}")
    
    def _recording_loop(self):
        """Main recording loop"""
        while self.is_recording and not self._stop_event.is_set():
            # Check if we need to start a new segment
            if (
                self.writer is None or
                (self.current_segment_start and
                 datetime.utcnow() - self.current_segment_start > self.segment_duration)
            ):
                self._start_new_segment()
            
            # Get frame from queue
            try:
                frame = self.frame_queue.get(timeout=1.0)
                if self.writer:
                    self.writer.write(frame)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Recording error: {e}")
    
    def _start_new_segment(self):
        """Start a new video segment"""
        # Close previous segment
        if self.writer:
            self.writer.release()
            self._save_segment_metadata()
        
        # Create new file
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        self.current_file = self.output_path / f"camera_{self.camera_id}_{timestamp}.mp4"
        
        # Ensure directory exists
        self.current_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Create writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.writer = cv2.VideoWriter(
            str(self.current_file),
            fourcc,
            self.fps,
            (self.width, self.height),
        )
        
        self.current_segment_start = datetime.utcnow()
        logger.info(f"New recording segment: {self.current_file}")
    
    def _save_segment_metadata(self):
        """Save segment metadata to database"""
        if not self.current_file or not self.current_segment_start:
            return
        
        # Get file size
        file_size = self.current_file.stat().st_size if self.current_file.exists() else 0
        
        # Calculate duration
        duration = (datetime.utcnow() - self.current_segment_start).total_seconds()
        
        # Save to database
        asyncio.create_task(self._save_recording_record(
            file_path=str(self.current_file),
            file_size=file_size,
            duration=duration,
        ))
    
    async def _save_recording_record(
        self,
        file_path: str,
        file_size: int,
        duration: float,
    ):
        """Save recording record to database"""
        async with async_session_maker() as session:
            recording = Recording(
                camera_id=self.camera_id,
                file_path=file_path,
                start_time=self.current_segment_start,
                end_time=datetime.utcnow(),
                duration_seconds=duration,
                file_size_bytes=file_size,
            )
            session.add(recording)
            await session.commit()
    
    def add_frame(self, frame: np.ndarray):
        """Add a frame to the recording queue"""
        try:
            self.frame_queue.put_nowait(frame)
        except queue.Full:
            # Drop frame if queue is full
            pass


class EventRecorder:
    """Records short clips for events"""
    
    def __init__(self, output_path: Path, pre_record_seconds: int = 5):
        self.output_path = output_path
        self.pre_record_seconds = pre_record_seconds
        self.frame_buffers: Dict[int, List] = {}  # camera_id -> frame buffer
        self.active_recordings: Dict[int, SegmentRecorder] = {}
    
    def add_frame(self, camera_id: int, frame: np.ndarray):
        """Add frame to buffer (for pre-event recording)"""
        if camera_id not in self.frame_buffers:
            self.frame_buffers[camera_id] = []
        
        buffer = self.frame_buffers[camera_id]
        buffer.append((datetime.utcnow(), frame.copy()))
        
        # Keep only last N seconds
        cutoff = datetime.utcnow() - timedelta(seconds=self.pre_record_seconds)
        while buffer and buffer[0][0] < cutoff:
            buffer.pop(0)
    
    async def start_event_recording(
        self,
        camera_id: int,
        event_type: str,
        duration_seconds: int = 30,
    ) -> str:
        """Start recording an event"""
        output_dir = self.output_path / "events" / str(camera_id)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"{event_type}_{timestamp}.mp4"
        
        # Get buffered frames
        buffer = self.frame_buffers.get(camera_id, [])
        
        # Create writer
        if buffer:
            height, width = buffer[0][1].shape[:2]
        else:
            height, width = 1080, 1920
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(
            str(output_file),
            fourcc,
            30,
            (width, height),
        )
        
        # Write buffered frames
        for _, frame in buffer:
            writer.write(frame)
        
        # Continue recording for duration
        end_time = datetime.utcnow() + timedelta(seconds=duration_seconds)
        
        while datetime.utcnow() < end_time:
            if camera_id in self.frame_buffers:
                buffer = self.frame_buffers[camera_id]
                if buffer:
                    writer.write(buffer[-1][1])
            await asyncio.sleep(1.0 / 30.0)
        
        writer.release()
        
        logger.info(f"Event recording saved: {output_file}")
        return str(output_file)


class RecordingService:
    """Main recording service"""
    
    def __init__(self):
        self.recorders: Dict[int, SegmentRecorder] = {}
        self.event_recorder: Optional[EventRecorder] = None
        self.storage_path = settings.storage_path
    
    async def initialize(self):
        """Initialize recording service"""
        self.event_recorder = EventRecorder(
            self.storage_path / "events",
            pre_record_seconds=5,
        )
        logger.info("Recording service initialized")
    
    async def shutdown(self):
        """Shutdown recording service"""
        for recorder in self.recorders.values():
            recorder.stop()
        self.recorders.clear()
        logger.info("Recording service shutdown complete")
    
    def start_recording(self, camera_id: int, fps: int = 30, resolution: str = "1920x1080"):
        """Start continuous recording for a camera"""
        if camera_id in self.recorders:
            return
        
        output_path = self.storage_path / "recordings" / str(camera_id)
        recorder = SegmentRecorder(
            camera_id,
            output_path,
            fps=fps,
            resolution=resolution,
            segment_duration_minutes=settings.segment_duration_minutes,
        )
        
        self.recorders[camera_id] = recorder
        recorder.start()
    
    def stop_recording(self, camera_id: int):
        """Stop recording for a camera"""
        if camera_id in self.recorders:
            self.recorders[camera_id].stop()
            del self.recorders[camera_id]
    
    def add_frame(self, camera_id: int, frame: np.ndarray, is_recording: bool = True):
        """Add frame to recorder(s)"""
        if is_recording and camera_id in self.recorders:
            self.recorders[camera_id].add_frame(frame)
        
        # Always add to event recorder buffer
        if self.event_recorder:
            self.event_recorder.add_frame(camera_id, frame)
    
    async def record_event(
        self,
        camera_id: int,
        event_type: str,
        duration_seconds: int = 30,
    ) -> str:
        """Record an event clip"""
        if not self.event_recorder:
            raise RuntimeError("Event recorder not initialized")
        
        return await self.event_recorder.start_event_recording(
            camera_id,
            event_type,
            duration_seconds,
        )


# Global instance
recording_service = RecordingService()
