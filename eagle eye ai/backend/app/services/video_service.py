"""
AI Eagle Eye - Simplified Video Capture
Lightweight, reliable camera handling
"""

import threading
import time
from typing import Dict, Optional

import cv2
import numpy as np
from loguru import logger


class CameraStream:
    """Simple camera stream handler"""

    def __init__(self, camera_id: int, source: str, source_type: str = "webcam"):
        self.camera_id = camera_id
        self.source = source
        self.source_type = source_type
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_running = False
        self.current_frame: Optional[np.ndarray] = None
        self.last_frame_time: float = 0
        self._thread: Optional[threading.Thread] = None
        self._frame_count = 0
        self._error_count = 0

    def start(self) -> bool:
        """Start camera stream"""
        if self.is_running:
            return True

        try:
            # Open camera
            if self.source_type == "webcam":
                self.cap = cv2.VideoCapture(int(self.source))
            else:
                self.cap = cv2.VideoCapture(self.source)

            if not self.cap or not self.cap.isOpened():
                logger.error(f"Camera {self.camera_id}: Failed to open")
                return False

            # Set properties (lightweight)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.cap.set(cv2.CAP_PROP_FPS, 20)

            self.is_running = True
            self._thread = threading.Thread(target=self._capture_loop, daemon=True)
            self._thread.start()

            logger.info(f"Camera {self.camera_id} started")
            return True

        except Exception as e:
            logger.error(f"Camera {self.camera_id} error: {e}")
            return False

    def stop(self):
        """Stop camera stream"""
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=2.0)
        if self.cap:
            self.cap.release()
        logger.info(f"Camera {self.camera_id} stopped")

    def _capture_loop(self):
        """Main capture loop"""
        while self.is_running:
            try:
                ret, frame = self.cap.read()
                if not ret:
                    self._error_count += 1
                    if self._error_count > 10:
                        logger.error(f"Camera {self.camera_id}: Too many errors")
                        self.is_running = False
                    time.sleep(0.1)
                    continue

                self.current_frame = frame
                self.last_frame_time = time.time()
                self._frame_count += 1
                self._error_count = 0

            except Exception as e:
                logger.error(f"Camera {self.camera_id} capture error: {e}")
                time.sleep(0.1)

    def get_frame(self) -> Optional[np.ndarray]:
        """Get latest frame"""
        return self.current_frame

    def is_healthy(self) -> bool:
        """Check if camera is working"""
        if not self.is_running:
            return False

        # Check if frame is recent
        if time.time() - self.last_frame_time > 5.0:
            return False

        return True

    def get_stats(self) -> Dict:
        """Get camera stats"""
        return {
            "frame_count": self._frame_count,
            "error_count": self._error_count,
            "fps": self._frame_count / max(1, time.time() - self.last_frame_time),
            "healthy": self.is_healthy(),
        }


class VideoService:
    """Simple video service manager"""

    def __init__(self):
        self.cameras: Dict[int, CameraStream] = {}
        self.max_cameras = 4

    def add_camera(
        self, camera_id: int, source: str, source_type: str = "webcam"
    ) -> bool:
        """Add camera to service"""
        if camera_id in self.cameras:
            logger.warning(f"Camera {camera_id} already exists")
            return False

        if len(self.cameras) >= self.max_cameras:
            logger.warning("Max cameras reached")
            return False

        stream = CameraStream(camera_id, source, source_type)
        self.cameras[camera_id] = stream
        return True

    def remove_camera(self, camera_id: int):
        """Remove camera"""
        if camera_id in self.cameras:
            self.cameras[camera_id].stop()
            del self.cameras[camera_id]

    def start_camera(self, camera_id: int) -> bool:
        """Start camera"""
        if camera_id not in self.cameras:
            return False
        return self.cameras[camera_id].start()

    def stop_camera(self, camera_id: int):
        """Stop camera"""
        if camera_id in self.cameras:
            self.cameras[camera_id].stop()

    def get_frame(self, camera_id: int) -> Optional[np.ndarray]:
        """Get frame from camera"""
        if camera_id not in self.cameras:
            return None
        return self.cameras[camera_id].get_frame()

    def get_all_frames(self) -> Dict[int, np.ndarray]:
        """Get all frames"""
        frames = {}
        for cam_id, stream in self.cameras.items():
            frame = stream.get_frame()
            if frame is not None:
                frames[cam_id] = frame
        return frames

    def get_status(self) -> Dict:
        """Get service status"""
        return {
            "cameras": {
                cam_id: stream.get_stats() for cam_id, stream in self.cameras.items()
            },
            "total_cameras": len(self.cameras),
            "active_cameras": sum(1 for s in self.cameras.values() if s.is_healthy()),
        }

    def shutdown(self):
        """Shutdown all cameras"""
        for camera in self.cameras.values():
            camera.stop()
        self.cameras.clear()
        logger.info("Video service shutdown complete")


# Global instance
video_service = VideoService()
