"""
Events API
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from app.models.database import Event
from app.core.database import get_db

router = APIRouter()


class EventResponse(BaseModel):
    id: int
    camera_id: int
    event_type: str
    severity: str
    timestamp: datetime
    end_timestamp: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    confidence: float
    metadata: dict
    snapshot_path: Optional[str] = None
    processed: bool
    ai_analysis: Optional[str] = None
    reviewed: bool
    dismissed: bool
    notes: Optional[str] = None
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[EventResponse])
async def get_events(
    camera_id: Optional[int] = None,
    event_type: Optional[str] = None,
    severity: Optional[str] = None,
    reviewed: Optional[bool] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(default=100, le=1000),
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """Get events with filters"""
    query = select(Event)
    
    if camera_id:
        query = query.where(Event.camera_id == camera_id)
    
    if event_type:
        query = query.where(Event.event_type == event_type)
    
    if severity:
        query = query.where(Event.severity == severity)
    
    if reviewed is not None:
        query = query.where(Event.reviewed == reviewed)
    
    if start_date:
        query = query.where(Event.timestamp >= start_date)
    
    if end_date:
        query = query.where(Event.timestamp <= end_date)
    
    query = query.order_by(Event.timestamp.desc()).limit(limit).offset(offset)
    
    result = await db.execute(query)
    events = result.scalars().all()
    
    return events


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(event_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific event"""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return event


@router.patch("/{event_id}/review")
async def review_event(
    event_id: int,
    reviewed: bool = True,
    notes: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Mark event as reviewed"""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    event.reviewed = reviewed
    if notes:
        event.notes = notes
    
    await db.commit()
    await db.refresh(event)
    
    return event


@router.patch("/{event_id}/dismiss")
async def dismiss_event(event_id: int, db: AsyncSession = Depends(get_db)):
    """Dismiss an event"""
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    event.dismissed = True
    await db.commit()
    await db.refresh(event)
    
    return event


@router.get("/stats/summary")
async def get_event_stats(
    camera_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get event statistics"""
    from sqlalchemy import func
    
    result = await db.execute(
        select(
            func.count(Event.id).label("total"),
            func.sum(func.case((Event.event_type == "motion", 1), else_=0)).label("motion"),
            func.sum(func.case((Event.event_type == "face", 1), else_=0)).label("face"),
            func.sum(func.case((Event.event_type == "object", 1), else_=0)).label("object"),
            func.sum(func.case((Event.reviewed == False, 1), else_=0)).label("unreviewed"),
        ).where(Event.camera_id == camera_id if camera_id else True)
    )
    
    stats = result.one()
    
    return {
        "total_events": stats.total or 0,
        "motion_events": stats.motion or 0,
        "face_events": stats.face or 0,
        "object_events": stats.object or 0,
        "unreviewed_events": stats.unreviewed or 0,
    }
