"""任务路由"""
from datetime import datetime, date, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from ..database import get_db
from ..models.task import Task, TaskStatus, Priority

router = APIRouter(prefix="/api/tasks", tags=["任务"])


@router.get("")
def list_tasks(
    db: Session = Depends(get_db),
    due_date: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
):
    """获取任务列表，默认返回今日任务"""
    if due_date:
        target_date = datetime.strptime(due_date, "%Y-%m-%d").date()
    else:
        target_date = date.today()

    query = db.query(Task).filter(Task.due_date == target_date)
    if status:
        query = query.filter(Task.status == TaskStatus(status))
    query = query.order_by(
        Task.priority.desc(),  # HIGH first
        Task.inherited_from_id.is_(None),  # Non-inherited first
        Task.created_at.asc()
    )
    return query.all()


@router.get("/stats/daily")
def daily_stats(date_str: Optional[str] = None, db: Session = Depends(get_db)):
    """获取指定日期任务统计数据"""
    target_date = date.today() if not date_str else datetime.strptime(date_str, "%Y-%m-%d").date()

    total = db.query(Task).filter(Task.due_date == target_date).count()
    completed = db.query(Task).filter(
        Task.due_date == target_date,
        Task.status == TaskStatus.COMPLETED
    ).count()
    in_progress = db.query(Task).filter(
        Task.due_date == target_date,
        Task.status == TaskStatus.IN_PROGRESS
    ).count()

    rate = (completed / total * 100) if total > 0 else 0
    return {
        "total": total,
        "completed": completed,
        "in_progress": in_progress,
        "completion_rate": round(rate, 1),
        "date": target_date.isoformat()
    }


@router.post("")
def create_task(
    task: dict,
    db: Session = Depends(get_db)
):
    """创建新任务"""
    # 检查今日任务数量上限
    today = date.today()
    today_count = db.query(Task).filter(
        Task.due_date == today,
        Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS])
    ).count()

    max_tasks = 5  # MVP 限制
    if today_count >= max_tasks:
        raise HTTPException(400, f"今日任务已达上限 ({max_tasks} 个)")

    deadline_str = task.get("deadline")
    if not deadline_str:
        deadline = datetime.utcnow() + timedelta(hours=12)
    else:
        deadline = datetime.fromisoformat(deadline_str.replace("Z", "+00:00"))
    due_date = deadline.date()

    db_task = Task(
        title=task["title"],
        description=task.get("description", ""),
        estimated_duration_min=task.get("estimated_duration_min", 25),
        deadline=deadline,
        priority=Priority(task.get("priority", "medium")),
        due_date=due_date,
        inherited_from_id=task.get("inherited_from_id"),
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.put("/{task_id}")
def update_task(task_id: int, updates: dict, db: Session = Depends(get_db)):
    """更新任务状态"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(404, "任务不存在")

    for key, value in updates.items():
        if hasattr(task, key):
            setattr(task, key, value)

    if updates.get("status") == TaskStatus.COMPLETED:
        task.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """删除任务"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(404, "任务不存在")
    db.delete(task)
    db.commit()
    return {"ok": True}


@router.post("/inherit-today")
def inherit_yesterday_tasks(db: Session = Depends(get_db)):
    """将昨日未完成的任务继承到今日"""
    yesterday = date.today() - timedelta(days=1)
    today = date.today()

    unfinished = db.query(Task).filter(
        Task.due_date == yesterday,
        Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS])
    ).all()

    inherited = []
    for task in unfinished:
        new_task = Task(
            title=task.title,
            description=task.description,
            estimated_duration_min=task.estimated_duration_min,
            deadline=task.deadline + timedelta(days=1),
            priority=task.priority,
            due_date=today,
            inherited_from_id=task.id,
        )
        db.add(new_task)
        inherited.append(new_task.id)

    db.commit()
    return {"inherited_count": len(inherited), "ids": inherited}


@router.get("/history")
def get_history(days: int = 7, db: Session = Depends(get_db)):
    """获取历史完成率数据（用于图表）"""
    today = date.today()
    history = []
    for i in range(days):
        d = today - timedelta(days=i)
        total = db.query(Task).filter(Task.due_date == d).count()
        completed = db.query(Task).filter(
            Task.due_date == d,
            Task.status == TaskStatus.COMPLETED
        ).count()
        rate = round(completed / total * 100, 1) if total > 0 else 0
        history.append({
            "date": d.isoformat(),
            "total": total,
            "completed": completed,
            "rate": rate,
        })
    return list(reversed(history))
