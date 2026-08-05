# 醒着 - Focus App

强提醒每日计划与番茄钟 PWA 应用。

## 技术栈
- 前端：Vue3 + Vant UI + Pinia + Vite + PWA
- 后端：FastAPI + SQLite
- 容器化：Docker + Docker Compose

## 快速启动

### 后端
```bash
cd /vol1/@apphome/trim.openclaw/data/workspace/focus-app
./start.sh
# 或直接用 Docker:
docker-compose up -d
```

后端地址：`http://localhost:8000`
API 文档：`http://localhost:8000/docs`

### 前端
```bash
cd frontend
npm install
npm run dev
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/tasks` | 获取任务列表 |
| POST | `/api/tasks` | 创建任务 |
| PUT | `/api/tasks/{id}` | 更新任务 |
| DELETE | `/api/tasks/{id}` | 删除任务 |
| GET | `/api/tasks/stats/daily` | 今日统计 |
| POST | `/api/tasks/inherit-today` | 继承昨日任务 |
| GET | `/api/pomodoro/sessions` | 番茄钟记录 |
| POST | `/api/pomodoro/start` | 开始番茄钟 |
| POST | `/api/pomodoro/{id}/complete` | 完成番茄钟 |
| GET | `/api/settings` | 获取设置 |
| PUT | `/api/settings` | 更新设置 |

## 项目结构
```
focus-app/
├── server/               # 后端
│   ├── main.py          # FastAPI 入口
│   ├── database.py      # 数据库连接
│   ├── models/          # 数据模型
│   └── routes/          # API 路由
├── frontend/            # 前端 (待实现)
├── Dockerfile
├── docker-compose.yml
└── PRD.md               # 产品需求文档
```
