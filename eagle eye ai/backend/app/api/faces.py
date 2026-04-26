"""
Known Faces API
"""
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel
import numpy as np
import json

from app.models.database import KnownFace
from app.core.database import get_db

router = APIRouter()


class FaceCreate(BaseModel):
    name: str
    description: Optional[str] = None
    alert_on_detection: bool = True


class FaceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None
    alert_on_detection: Optional[bool] = None


class FaceResponse(BaseModel):
    id: int
    camera_id: Optional[int] = None
    name: str
    description: Optional[str] = None
    enabled: bool
    alert_on_detection: bool
    detection_count: int
    last_detected_at: Optional[str] = None
    sample_images: list
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[FaceResponse])
async def get_faces(
    camera_id: Optional[int] = None,
    enabled: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get all known faces"""
    query = select(KnownFace)
    
    if camera_id:
        query = query.where(KnownFace.camera_id == camera_id)
    
    if enabled is not None:
        query = query.where(KnownFace.enabled == enabled)
    
    result = await db.execute(query)
    faces = result.scalars().all()
    
    return faces


@router.get("/{face_id}", response_model=FaceResponse)
async def get_face(face_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific face"""
    result = await db.execute(select(KnownFace).where(KnownFace.id == face_id))
    face = result.scalar_one_or_none()
    
    if not face:
        raise HTTPException(status_code=404, detail="Face not found")
    
    return face


@router.post("", response_model=FaceResponse)
async def create_face(
    face: FaceCreate,
    embedding: str,  # JSON-serialized numpy array
    db: AsyncSession = Depends(get_db),
):
    """Create a new known face"""
    # Validate embedding
    try:
        embedding_array = np.array(json.loads(embedding))
        if embedding_array.shape != (128,):
            raise HTTPException(status_code=400, detail="Invalid embedding shape")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid embedding: {str(e)}")
    
    db_face = KnownFace(
        name=face.name,
        description=face.description,
        alert_on_detection=face.alert_on_detection,
        encoding=embedding,
    )
    
    db.add(db_face)
    await db.commit()
    await db.refresh(db_face)
    
    return db_face


@router.put("/{face_id}", response_model=FaceResponse)
async def update_face(face_id: int, face: FaceUpdate, db: AsyncSession = Depends(get_db)):
    """Update a face"""
    result = await db.execute(select(KnownFace).where(KnownFace.id == face_id))
    db_face = result.scalar_one_or_none()
    
    if not db_face:
        raise HTTPException(status_code=404, detail="Face not found")
    
    update_data = face.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_face, field, value)
    
    await db.commit()
    await db.refresh(db_face)
    
    return db_face


@router.delete("/{face_id}")
async def delete_face(face_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a face"""
    result = await db.execute(select(KnownFace).where(KnownFace.id == face_id))
    db_face = result.scalar_one_or_none()
    
    if not db_face:
        raise HTTPException(status_code=404, detail="Face not found")
    
    await db.delete(db_face)
    await db.commit()
    
    return {"message": "Face deleted successfully"}


@router.post("/{face_id}/image")
async def add_face_image(
    face_id: int,
    image: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Add a sample image for a face"""
    result = await db.execute(select(KnownFace).where(KnownFace.id == face_id))
    db_face = result.scalar_one_or_none()
    
    if not db_face:
        raise HTTPException(status_code=404, detail="Face not found")
    
    # Save image
    from pathlib import Path
    from app.core.config import settings
    
    image_path = settings.storage_path / "faces" / f"{face_id}_{image.filename}"
    
    with open(image_path, "wb") as f:
        content = await image.read()
        f.write(content)
    
    # Update sample images list
    sample_images = db_face.sample_images or []
    sample_images.append(str(image_path))
    db_face.sample_images = sample_images
    
    await db.commit()
    await db.refresh(db_face)
    
    return {"message": "Image added successfully", "path": str(image_path)}
