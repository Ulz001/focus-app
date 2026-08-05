"""主应用入口"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .routes import tasks, pomodoro, settings


# API Key 认证 - Android App 使用
ANDROID_API_KEY = os.getenv("ANDROID_API_KEY", "xingzhe-default-key-change-in-production")


async def api_key_auth(request: Request):
    """简单的 API Key 认证中间件"""
    key = request.headers.get("X-API-Key")
    if key != ANDROID_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    init_db()
    yield
    # 关闭时清理


app = FastAPI(
    title="醒着 API",
    description="强提醒每日计划与番茄钟后端",
    version="1.1.0",
    lifespan=lifespan,
)

# CORS - 允许 Android App 访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(tasks.router)
app.include_router(pomodoro.router)
app.include_router(settings.router)


@app.get("/")
def root():
    return {"message": "醒着 API 运行中", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.1.0"}
