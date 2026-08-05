"""任务数据模型"""
import enum
from datetime import date, datetime
from sqlalchemy import Column, Integer, String, DateTime, Date, Boolean, Enum
from ..database import Base


class Priority(str, enum.Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(String(500), nullable=True, default="")
    estimated_duration_min = Column(Integer, default=25)
    deadline = Column(DateTime, nullable=False)
    priority = Column(Enum(Priority), default=Priority.MEDIUM, nullable=False)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, nullable=False)
    due_date = Column(Date, nullable=False)  # 关联的日期
    inherited_from_id = Column(Integer, nullable=True)  # 是否继承自昨日未完成任务
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    notification_count = Column(Integer, default=0)  # 已提醒次数

    def __repr__(self):
        return f"<Task(id={self.id}, title='{self.title}', status='{self.status.value}')>"
