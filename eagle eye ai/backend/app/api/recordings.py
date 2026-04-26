"""
Recordings API
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from app.models.database import Recording
from app.core.database import get_db

router = APIRouter()


class RecordingResponse(BaseModel):
    id: int
    camera_id: int
    file_path: str
    thumbnail_path: Optional[str] = None
    start_time: datetime
    end_time: datetime
    duration_seconds: float
    file_size_bytes: int
    triggered_by_motion: bool
    triggered_by_face: bool
    triggered_by_object: bool
    detected_faces: list
    detected_objects: list
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[RecordingResponse])
async def get_recordings(
    camera_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(default=100, le=1000),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """Get recordings with filters"""
    query = select(Recording)
    
    if camera_id:
        query = query.where(Recording.camera_id == camera_id)
    
    if start_date:
        query = query.where(Recording.start_time >= start_date)
    
    if end_date:
        query = query.where(Recording.end_time <= end_date)
    
    query = query.order_by(Recording.start_time.desc()).limit(limit).offset(offset)
    
    result = await db.execute(query)
    recordings = result.scalars().all()
    
    return recordings


@router.get("/{recording_id}", response_model=RecordingResponse)
async def get_recording(recording_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific recording"""
    result = await db.execute(select(Recording).where(Recording.id == recording_id))
    recording = result.scalar_one_or_none()
    
    if not recording:
        raise HTTPException(status_code=404, detail="Recording not found")
    
    return recording


@router.delete("/{recording_id}")
async def delete_recording(recording_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a recording"""
    result = await db.execute(select(Recording).where(Recording.id == recording_id))
    recording = result.scalar_one_or_none()
    
    if not recording:
        raise HTTPException(status_code=404, detail="Recording not found")
    
    # TODO: Delete actual file
    
    await db.delete(recording)
    await db.commit()
    
    return {"message": "Recording deleted successfully"}


@router.get("/stats/summary")
async def get_recording_stats(
    camera_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get recording statistics"""
    query = select(
        func.count(Recording.id).label("total_recordings"),
        func.sum(Recording.duration_seconds).label("total_duration"),
        func.sum(Recording.file_size_bytes).label("total_size"),
    )
    
    if camera_id:
        query = query.where(Recording.camera_id == camera_id)
    
    result = await db.execute(query)
    stats = result.one()
    
    return {
        "total_recordings": stats.total_recordings or 0,
        "total_duration_seconds": stats.total_duration or 0,
        "total_size_bytes": stats.total_size or 0,
        "total_size_gb": (stats.total_size or 0) / (1024 ** 3),
    }
