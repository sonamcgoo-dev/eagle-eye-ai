"""
Camera management API
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from pydantic import BaseModel

from app.models.database import Camera
from app.core.database import get_db

router = APIRouter()


class CameraCreate(BaseModel):
    name: str
    source: str
    source_type: str = "webcam"
    enabled: bool = True
    resolution: str = "1920x1080"
    fps: int = 30


class CameraUpdate(BaseModel):
    name: str | None = None
    enabled: bool | None = None
    resolution: str | None = None
    fps: int | None = None
    brightness: int | None = None
    contrast: int | None = None
    saturation: int | None = None
    recording_enabled: bool | None = None
    motion_detection: bool | None = None
    face_detection: bool | None = None
    object_detection: bool | None = None
    motion_threshold: int | None = None


class CameraResponse(BaseModel):
    id: int
    name: str
    source: str
    source_type: str
    enabled: bool
    resolution: str
    fps: int
    recording_enabled: bool
    motion_detection: bool
    face_detection: bool
    object_detection: bool
    motion_threshold: int
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[CameraResponse])
async def get_cameras(db: AsyncSession = Depends(get_db)):
    """Get all cameras"""
    result = await db.execute(select(Camera))
    cameras = result.scalars().all()
    return cameras


@router.get("/{camera_id}", response_model=CameraResponse)
async def get_camera(camera_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific camera"""
    result = await db.execute(select(Camera).where(Camera.id == camera_id))
    camera = result.scalar_one_or_none()
    
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    return camera


@router.post("", response_model=CameraResponse)
async def create_camera(camera: CameraCreate, db: AsyncSession = Depends(get_db)):
    """Create a new camera"""
    db_camera = Camera(
        name=camera.name,
        source=camera.source,
        source_type=camera.source_type,
        enabled=camera.enabled,
        resolution=camera.resolution,
        fps=camera.fps,
    )
    
    db.add(db_camera)
    await db.commit()
    await db.refresh(db_camera)
    
    return db_camera


@router.put("/{camera_id}", response_model=CameraResponse)
async def update_camera(camera_id: int, camera: CameraUpdate, db: AsyncSession = Depends(get_db)):
    """Update a camera"""
    result = await db.execute(select(Camera).where(Camera.id == camera_id))
    db_camera = result.scalar_one_or_none()
    
    if not db_camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    # Update fields
    update_data = camera.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_camera, field, value)
    
    await db.commit()
    await db.refresh(db_camera)
    
    return db_camera


@router.delete("/{camera_id}")
async def delete_camera(camera_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a camera"""
    result = await db.execute(select(Camera).where(Camera.id == camera_id))
    db_camera = result.scalar_one_or_none()
    
    if not db_camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    await db.delete(db_camera)
    await db.commit()
    
    return {"message": "Camera deleted successfully"}


@router.post("/{camera_id}/start")
async def start_camera(camera_id: int, db: AsyncSession = Depends(get_db)):
    """Start camera stream"""
    result = await db.execute(select(Camera).where(Camera.id == camera_id))
    db_camera = result.scalar_one_or_none()
    
    if not db_camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    db_camera.enabled = True
    await db.commit()
    
    # TODO: Signal video service to start stream
    
    return {"message": f"Camera {db_camera.name} started"}


@router.post("/{camera_id}/stop")
async def stop_camera(camera_id: int, db: AsyncSession = Depends(get_db)):
    """Stop camera stream"""
    result = await db.execute(select(Camera).where(Camera.id == camera_id))
    db_camera = result.scalar_one_or_none()
    
    if not db_camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    db_camera.enabled = False
    await db.commit()
    
    # TODO: Signal video service to stop stream
    
    return {"message": f"Camera {db_camera.name} stopped"}
