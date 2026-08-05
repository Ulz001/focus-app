"""番茄钟路由"""
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.pomodoro import PomodoroSession
from ..models.task import Task

router = APIRouter(prefix="/api/pomodoro", tags=["番茄钟"])


@router.get("/sessions")
def list_sessions(
    days: int = 7,
    db: Session = Depends(get_db)
):
    """获取最近N天的番茄钟记录"""
    since = datetime.utcnow() - timedelta(days=days)
    sessions = db.query(PomodoroSession).filter(
        PomodoroSession.started_at >= since
    ).order_by(PomodoroSession.started_at.desc()).all()
    return sessions


@router.post("/start")
def start_session(data: dict, db: Session = Depends(get_db)):
    """开始一个新的番茄钟"""
    task_id = data.get("task_id")
    if task_id:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise HTTPException(404, "任务不存在")
        task.status = "in_progress"
        db.commit()

    focus_duration = data.get("focus_duration_sec", 1500)
    session = PomodoroSession(
        task_id=task_id,
        focus_duration_sec=focus_duration,
        break_duration_sec=data.get("break_duration_sec", 300),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.post("/{session_id}/pause")
def pause_session(session_id: int, db: Session = Depends(get_db)):
    """暂停番茄钟"""
    session = db.query(PomodoroSession).filter(PomodoroSession.id == session_id).first()
    if not session:
        raise HTTPException(404, "会话不存在")
    session.status = "paused"
    db.commit()
    return session


@router.post("/{session_id}/resume")
def resume_session(session_id: int, db: Session = Depends(get_db)):
    """恢复番茄钟"""
    session = db.query(PomodoroSession).filter(PomodoroSession.id == session_id).first()
    if not session:
        raise HTTPException(404, "会话不存在")
    session.status = "running"
    db.commit()
    return session


@router.post("/{session_id}/complete")
def complete_session(session_id: int, db: Session = Depends(get_db)):
    """完成番茄钟"""
    session = db.query(PomodoroSession).filter(PomodoroSession.id == session_id).first()
    if not session:
        raise HTTPException(404, "会话不存在")
    session.status = "completed"
    session.completed_at = datetime.utcnow()
    session.total_break_time_sec = session.break_duration_sec

    # 关联任务标记完成（如果绑定）
    if session.task_id:
        task = db.query(Task).filter(Task.id == session.task_id).first()
        if task:
            task.status = "completed"
            task.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(session)
    return session


@router.delete("/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db)):
    """删除番茄钟会话"""
    session = db.query(PomodoroSession).filter(PomodoroSession.id == session_id).first()
    if not session:
        raise HTTPException(404, "会话不存在")
    db.delete(session)
    db.commit()
    return {"ok": True}


@router.get("/stats/daily")
def daily_pomodoro_stats(date_str: Optional[str] = None, db: Session = Depends(get_db)):
    """获取指定日期的番茄钟统计"""
    target_date = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else datetime.utcnow().date()
    next_date = target_date + timedelta(days=1)

    sessions = db.query(PomodoroSession).filter(
        PomodoroSession.started_at >= datetime.combine(target_date, datetime.min.time()),
        PomodoroSession.started_at < datetime.combine(next_date, datetime.min.time()),
        PomodoroSession.status == "completed"
    ).all()

    count = len(sessions)
    total_focus_min = sum(s.focus_duration_sec for s in sessions) // 60
    total_break_min = sum(s.total_break_time_sec for s in sessions) // 60

    return {
        "date": target_date.isoformat(),
        "sessions": count,
        "focus_minutes": total_focus_min,
        "break_minutes": total_break_min,
    }
