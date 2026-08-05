"""用户设置数据模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from ..database import Base


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)
    theme = Column(String(20), default="dark")  # dark/light
    focus_duration_min = Column(Integer, default=25)
    short_break_min = Column(Integer, default=5)
    long_break_min = Column(Integer, default=15)
    max_daily_tasks = Column(Integer, default=5)
    notification_count = Column(Integer, default=3)  # 最大提醒次数
    sound_enabled = Column(Boolean, default=True)
    vibrate_enabled = Column(Boolean, default=True)
    dnd_start = Column(String(5), default="23:00")  # 免打扰开始
    dnd_end = Column(String(5), default="07:00")  # 免打扰结束
    settings = Column(JSON, default={})  # 扩展设置
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<UserSettings(id={self.id})>"
