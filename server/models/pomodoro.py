"""番茄钟会话数据模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base


class PomodoroSession(Base):
    __tablename__ = "pomodoro_sessions"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    focus_duration_sec = Column(Integer, default=1500)  # 专注时长（秒）
    break_duration_sec = Column(Integer, default=300)  # 休息时长（秒）
    status = Column(String(20), default="running")  # running/paused/completed/skipped
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    total_break_time_sec = Column(Integer, default=0)  # 累计休息时长

    task = relationship("Task", backref="pomodoro_sessions")

    def __repr__(self):
        return f"<PomodoroSession(id={self.id}, status='{self.status}')>"
