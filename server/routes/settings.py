"""设置路由"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.settings import UserSettings

router = APIRouter(prefix="/api/settings", tags=["设置"])


@router.get("")
def get_settings(db: Session = Depends(get_db)):
    """获取用户设置"""
    settings = db.query(UserSettings).first()
    if not settings:
        settings = UserSettings()
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


@router.put("")
def update_settings(data: dict, db: Session = Depends(get_db)):
    """更新用户设置"""
    settings = db.query(UserSettings).first()
    if not settings:
        settings = UserSettings()
        db.add(settings)

    updatable = [
        "theme", "focus_duration_min", "short_break_min", "long_break_min",
        "max_daily_tasks", "notification_count", "sound_enabled",
        "vibrate_enabled", "dnd_start", "dnd_end",
    ]
    for key in updatable:
        if key in data:
            setattr(settings, key, data[key])

    db.commit()
    db.refresh(settings)
    return settings
