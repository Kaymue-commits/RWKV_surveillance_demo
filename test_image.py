import requests
import base64
import os
from PIL import Image
import numpy as np
import cv2

API_URL = 'http://localhost:8080/infer'

# 创建一个简单的测试图像
print("创建测试图像...")
# 创建一个416x416的彩色图像，白色背景
img = np.ones((416, 416, 3), dtype=np.uint8) * 255

# 添加一个大的矩形作为更明显的目标
cv2.rectangle(img, (50, 50), (350, 350), (0, 0, 255), -1)  # 大红色方块

# 添加一些文字，可能会被识别为某些对象
font = cv2.FONT_HERSHEY_SIMPLEX
cv2.putText(img, 'CAR', (150, 200), font, 2, (255, 255, 255), 3, cv2.LINE_AA)

# 保存图像
img_path = 'test_image.jpg'
cv2.imwrite(img_path, img)
print(f"测试图像已保存到 {img_path}")

# 读取并编码图像
with open(img_path, 'rb') as f:
    img_bytes = f.read()

img_base64 = base64.b64encode(img_bytes).decode('utf-8')
print(f"图像大小：{len(img_bytes) / 1024:.2f} KB")

# 构建请求数据
payload = {
    "image": img_base64,
    "options": {
        "conf": 0.05,  # 进一步降低置信度阈值以提高检测灵敏度
        "iou": 0.45
    }
}

print("发送图像请求到API服务器...")
response = requests.post(API_URL, json=payload)
print(f"响应状态码：{response.status_code}")

if response.status_code == 200:
    result = response.json()
    print(f"处理状态：{'成功' if result['ok'] else '失败'}")
    if result['ok']:
        print(f"检测到的目标数量：{len(result['detections'])}")
        for i, det in enumerate(result['detections']):
            print(f"目标 {i+1}:")
            print(f"  类别: {det['label']}")
            print(f"  置信度: {det['conf']:.2f}")
            print(f"  坐标: ({det['box']['x1']:.0f}, {det['box']['y1']:.0f}) - ({det['box']['x2']:.0f}, {det['box']['y2']:.0f})")
        print(f"分析结果: {result['analysis']}")
    else:
        print(f"错误信息: {result.get('message', '未知错误')}")
else:
    print(f"请求失败: {response.text}")

# 清理
if os.path.exists(img_path):
    os.remove(img_path)
    print(f"已删除测试图像 {img_path}")

print("图像测试完成！")