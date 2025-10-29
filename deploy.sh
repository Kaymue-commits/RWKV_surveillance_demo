#!/bin/bash
# YOLOv8 目标检测项目部署脚本

echo "========================================"
echo "        YOLOv8 项目部署脚本             "
echo "========================================"

# 检查Python版本
echo "\n检查Python版本..."
python --version

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "\n创建Python虚拟环境..."
    python -m venv venv
fi

# 激活虚拟环境
echo "\n激活虚拟环境..."
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate  # Linux/Mac
elif [ -f "venv/Scripts/activate" ]; then
    .\venv\Scripts\activate  # Windows
fi

# 更新pip
echo "\n更新pip..."
pip install --upgrade pip

# 安装依赖
echo "\n安装Python依赖..."
pip install -r requirements.txt

# 检查模型文件
if [ ! -f "yolov8n.pt" ]; then
    echo "\n下载YOLOv8模型..."
    python download_yolo_model.py
else
    echo "\n模型文件已存在，跳过下载"
fi

# 启动API服务器
echo "\n启动API服务器..."
if [ -f "venv/bin/uvicorn" ]; then
    venv/bin/uvicorn api_server:app --host 0.0.0.0 --port 8080 --reload &
elif [ -f "venv/Scripts/uvicorn.exe" ]; then
    start "YOLO API Server" .\venv\Scripts\uvicorn.exe api_server:app --host 0.0.0.0 --port 8080 --reload
else
    uvicorn api_server:app --host 0.0.0.0 --port 8080 --reload &
fi

# 等待服务器启动
sleep 3

# 验证服务器状态
echo "\n验证API服务器状态..."
curl -s http://localhost:8080/health | python -m json.tool

echo "\n========================================"
echo "部署完成！"
echo "API服务器运行在: http://localhost:8080"
echo "\n要启动前端项目，请运行:"
echo "cd web-ui && npm install && npm run dev"
echo "========================================"