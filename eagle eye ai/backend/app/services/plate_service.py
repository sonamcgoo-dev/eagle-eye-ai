"""
License Plate Recognition Service
"""
import cv2
import numpy as np
import easyocr
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from loguru import logger
from sqlalchemy import select
from app.core.database import async_session_maker
from app.models.database import LicensePlate, Event


class LicensePlateService:
    """ALPR service using EasyOCR"""
    
    def __init__(self):
        self.reader = None
        self.enabled = True
        self.confidence_threshold = 0.7
        self._initialized = False
    
    def initialize(self):
        """Initialize EasyOCR reader"""
        if not self._initialized:
            try:
                logger.info("Initializing EasyOCR for license plate recognition...")
                self.reader = easyocr.Reader(
                    ['en'],
                    gpu=False,  # Set True if you have CUDA
                    verbose=False
                )
                self._initialized = True
                logger.info("EasyOCR initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize EasyOCR: {e}")
                self.enabled = False
    
    def detect_plates(self, frame: np.ndarray) -> List[Dict]:
        """Detect license plates in a frame"""
        if not self.enabled or not self._initialized:
            return []
        
        results = []
        
        try:
            # Detect plates (simplified - in production use YOLO to find plates first)
            # For now, detect text in lower portion of frame where plates typically are
            height, width = frame.shape[:2]
            roi = frame[int(height * 0.5):, :]  # Bottom half
            
            # Run OCR
            ocr_results = self.reader.readtext(roi)
            
            for (bbox, text, confidence) in ocr_results:
                if confidence >= self.confidence_threshold:
                    # Simple plate validation (adjust for your region)
                    if self._is_valid_plate(text):
                        # Adjust bbox coordinates to full frame
                        adjusted_bbox = [
                            [bbox[0][0], bbox[0][1] + int(height * 0.5)],
                            [bbox[1][0], bbox[1][1] + int(height * 0.5)],
                            [bbox[2][0], bbox[2][1] + int(height * 0.5)],
                            [bbox[3][0], bbox[3][1] + int(height * 0.5)],
                        ]
                        
                        results.append({
                            "plate_text": text.strip().upper(),
                            "confidence": confidence,
                            "bbox": adjusted_bbox,
                            "timestamp": datetime.utcnow(),
                        })
            
            if results:
                logger.info(f"Detected {len(results)} license plate(s)")
            
        except Exception as e:
            logger.error(f"Plate detection error: {e}")
        
        return results
    
    def _is_valid_plate(self, text: str) -> bool:
        """Validate if text looks like a license plate"""
        import re
        # Simple pattern: 3-8 chars, letters and numbers
        # Adjust for your country's plate format
        pattern = r'^[A-Z0-9]{3,8}$'
        return bool(re.match(pattern, text.strip().upper()))
    
    async def track_plate(self, plate_text: str, camera_id: int, confidence: float):
        """Track plate sightings and detect repeats"""
        async with async_session_maker() as session:
            # Look for existing plate
            result = await session.execute(
                select(LicensePlate).where(
                    LicensePlate.plate_text == plate_text,
                    LicensePlate.camera_id == camera_id
                )
            )
            plate = result.scalar_one_or_none()
            
            is_repeat = False
            is_watched = False
            
            if plate:
                # Update existing
                plate.last_seen = datetime.utcnow()
                plate.sighting_count += 1
                is_repeat = True
                is_watched = plate.is_watched
                
                # Check if persistent threat (seen multiple times in window)
                from app.core.config import settings
                window = timedelta(minutes=settings.repeat_match_window)
                if plate.first_seen < datetime.utcnow() - window:
                    # Reset if first seen is too old
                    plate.first_seen = datetime.utcnow()
                    plate.sighting_count = 1
            else:
                # New plate
                plate = LicensePlate(
                    plate_text=plate_text,
                    confidence=confidence,
                    camera_id=camera_id,
                )
                session.add(plate)
            
            await session.commit()
            
            return {
                "is_repeat": is_repeat,
                "is_watched": is_watched,
                "sighting_count": plate.sighting_count,
                "first_seen": plate.first_seen,
            }


# Global instance
plate_service = LicensePlateService()
