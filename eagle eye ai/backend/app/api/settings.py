"""
Settings API
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Any, Dict
from pydantic import BaseModel

from app.models.database import SystemSettings
from app.core.database import get_db

router = APIRouter()


class SettingResponse(BaseModel):
    key: str
    value: Any
    value_type: str
    description: str | None = None
    
    class Config:
        from_attributes = True


class SettingUpdate(BaseModel):
    value: Any


@router.get("", response_model=Dict[str, SettingResponse])
async def get_all_settings(db: AsyncSession = Depends(get_db)):
    """Get all system settings"""
    result = await db.execute(select(SystemSettings))
    settings = result.scalars().all()
    
    return {s.key: s for s in settings}


@router.get("/{key}", response_model=SettingResponse)
async def get_setting(key: str, db: AsyncSession = Depends(get_db)):
    """Get a specific setting"""
    result = await db.execute(select(SystemSettings).where(SystemSettings.key == key))
    setting = result.scalar_one_or_none()
    
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
    
    return setting


@router.put("/{key}", response_model=SettingResponse)
async def update_setting(
    key: str,
    setting_data: SettingUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a setting"""
    result = await db.execute(select(SystemSettings).where(SystemSettings.key == key))
    setting = result.scalar_one_or_none()
    
    if not setting:
        # Create new setting
        setting = SystemSettings(
            key=key,
            value=setting_data.value,
            value_type=type(setting_data.value).__name__,
        )
        db.add(setting)
    else:
        setting.value = setting_data.value
        setting.value_type = type(setting_data.value).__name__
    
    await db.commit()
    await db.refresh(setting)
    
    return setting


@router.delete("/{key}")
async def delete_setting(key: str, db: AsyncSession = Depends(get_db)):
    """Delete a setting"""
    result = await db.execute(select(SystemSettings).where(SystemSettings.key == key))
    setting = result.scalar_one_or_none()
    
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
    
    await db.delete(setting)
    await db.commit()
    
    return {"message": "Setting deleted successfully"}
