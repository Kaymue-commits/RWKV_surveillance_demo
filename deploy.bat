@echo off
REM YOLOv8 目标检测项目Windows部署脚本

cls
echo ========================================
echo         YOLOv8 项目部署脚本            
echo ========================================

REM 检查Python版本
echo.
echo 检查Python版本...
python --version

REM 创建虚拟环境（如果不存在）
if not exist "venv" (
    echo.
    echo 创建Python虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
echo.
echo 激活虚拟环境...
call venv\Scripts\activate.bat

REM 更新pip
echo.
echo 更新pip...
pip install --upgrade pip

REM 安装依赖
echo.
echo 安装Python依赖...
pip install -r requirements.txt

REM 检查模型文件
if not exist "yolov8n.pt" (
    echo.
    echo 下载YOLOv8模型...
    python download_yolo_model.py
) else (
    echo.
    echo 模型文件已存在，跳过下载
)

REM 启动API服务器
echo.
echo 启动API服务器...
start "YOLO API Server" cmd /k "call venv\Scripts\activate.bat && uvicorn api_server:app --host 0.0.0.0 --port 8080 --reload"

REM 等待服务器启动
echo.
echo 等待服务器启动...
ping -n 3 127.0.0.1 > nul

REM 验证服务器状态
echo.
echo 验证API服务器状态...
python -c "import requests; print(requests.get('http://localhost:8080/health').json())"

echo.
echo ========================================
echo 部署完成！
echo API服务器运行在: http://localhost:8080
echo.
echo 要启动前端项目，请运行:
echo cd web-ui ^&^& npm install ^&^& npm run dev
echo ========================================

pause