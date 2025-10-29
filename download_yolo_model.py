import os
import requests

print("下载官方YOLOv8模型...")

# 官方YOLOv8n模型URL
MODEL_URL = "https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt"
MODEL_PATH = os.path.join(os.path.dirname(__file__), "yolov8n.pt")

if os.path.exists(MODEL_PATH):
    print(f"模型文件 {MODEL_PATH} 已存在，跳过下载")
else:
    print(f"开始下载模型到 {MODEL_PATH}")
    try:
        # 发送GET请求下载模型
        response = requests.get(MODEL_URL, stream=True)
        response.raise_for_status()  # 检查请求是否成功
        
        # 获取文件大小
        total_size = int(response.headers.get('content-length', 0))
        downloaded_size = 0
        
        # 写入文件
        with open(MODEL_PATH, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded_size += len(chunk)
                    if total_size > 0:
                        progress = (downloaded_size / total_size) * 100
                        print(f"下载进度: {progress:.1f}%", end='\r')
        
        print(f"\n模型下载成功: {MODEL_PATH}")
        print(f"文件大小: {os.path.getsize(MODEL_PATH) / (1024 * 1024):.2f} MB")
        
    except Exception as e:
        print(f"下载失败: {str(e)}")
        # 如果下载失败，删除部分文件
        if os.path.exists(MODEL_PATH):
            os.remove(MODEL_PATH)
            print("已删除部分下载的文件")

# 验证模型是否可加载
print("验证模型是否可加载...")
try:
    from ultralytics import YOLO
    model = YOLO(MODEL_PATH)
    print(f"模型加载成功: {model.task}")
    print(f"模型类别数量: {len(model.names)}")
    print("验证通过！")
except Exception as e:
    print(f"模型验证失败: {str(e)}")

print("下载和验证完成！")