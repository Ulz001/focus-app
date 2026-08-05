#!/bin/bash
# 启动后端服务
set -e

echo "=== 醒着 - 后端服务 ==="
cd /vol1/@apphome/trim.openclaw/data/workspace/focus-app

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

source venv/bin/activate

# 安装依赖
pip install -q -r server/requirements.txt

# 运行
echo "启动服务 (http://localhost:8000)..."
uvicorn server.main:app --host 0.0.0.0 --port 8000 --reload
