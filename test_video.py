import base64
import requests
import os
import time

# 测试视频文件路径（使用demo_video目录中的另一个真实视频）
VIDEO_PATH = 'demo_video/飞书20251029-120356.mp4'
API_URL = 'http://localhost:8080/infer/video'

print("开始测试YOLOv12视频处理功能...")

# 检查视频文件是否存在
if not os.path.exists(VIDEO_PATH):
    print(f"错误：找不到视频文件 {VIDEO_PATH}")
    print("请将测试视频文件放在当前目录并重命名为test_video.mp4")
    # 创建一个很小的测试视频文件（如果没有）
    import cv2
    import numpy as np
    
    # 创建一个简单的黑色视频
    height, width = 224, 224
    fps = 5
    duration = 2  # 2秒
    total_frames = fps * duration
    
    # 创建VideoWriter对象
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(VIDEO_PATH, fourcc, fps, (width, height))
    
    # 生成简单的测试帧（黑色背景，添加一些彩色方块作为"物体"）
    for i in range(total_frames):
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # 添加一些彩色方块
        if i % 2 == 0:
            cv2.rectangle(frame, (50, 50), (100, 100), (0, 255, 0), -1)  # 绿色方块
        if i % 3 == 0:
            cv2.rectangle(frame, (120, 120), (170, 170), (0, 0, 255), -1)  # 红色方块
        
        out.write(frame)
    
    out.release()
    print(f"已创建测试视频文件：{VIDEO_PATH}")

# 读取视频文件并编码为base64
try:
    with open(VIDEO_PATH, 'rb') as f:
        video_bytes = f.read()
    
    video_base64 = base64.b64encode(video_bytes).decode('utf-8')
    print(f"视频文件大小：{len(video_bytes) / 1024:.2f} KB")
    print(f"base64编码后长度：{len(video_base64)} 字符")
    
    # 构建请求数据 - 降低置信度阈值以增加检测灵敏度
    payload = {
        "video": video_base64,
        "options": {
            "conf": 0.1,  # 降低置信度阈值
            "iou": 0.45
        },
        "fps": 5.0  # 增加采样率，每秒处理5帧
    }
    print("使用降低的置信度阈值(0.1)和更高的采样率(5fps)进行测试...")
    
    # 发送请求到API
    print("发送请求到API服务器...")
    start_time = time.time()
    response = requests.post(API_URL, json=payload)
    end_time = time.time()
    
    print(f"请求耗时：{end_time - start_time:.2f} 秒")
    print(f"响应状态码：{response.status_code}")
    
    # 解析响应
    if response.status_code == 200:
        result = response.json()
        print("\n处理结果：")
        print(f"处理状态：{'成功' if result['ok'] else '失败'}")
        
        if result['ok']:
            print(f"处理耗时：{result['time_ms']:.2f} ms")
            print(f"视频信息：FPS={result['video_info']['fps']}, 总帧数={result['video_info']['total_frames']}")
            print(f"处理帧数：{result['video_info']['processed_frames']}")
            print(f"采样间隔：{result['video_info']['sample_interval']}")
            print(f"总体分析：")
            print(f"  检测到的目标总数：{result['overall_analysis']['total']}")
            print(f"  各类别统计：{result['overall_analysis']['counts']}")
            print(f"\n前3帧的检测结果：")
            for i, frame_result in enumerate(result['frames_results'][:3]):
                print(f"  帧 {frame_result['frame_idx']}：检测到 {len(frame_result['detections'])} 个目标")
            # 如果有检测结果，显示详细信息
            if frame_result['detections']:
                for det in frame_result['detections'][:2]:  # 只显示前两个检测结果
                    print(f"    - 目标: {det['label']}, 置信度: {det['conf']:.2f}")
                    print(f"      坐标: ({det['box']['x1']:.0f}, {det['box']['y1']:.0f}) - ({det['box']['x2']:.0f}, {det['box']['y2']:.0f})")
        else:
            print(f"错误信息：{result.get('message', '未知错误')}")
    else:
        print(f"请求失败：{response.text}")
        
except Exception as e:
    print(f"测试过程中发生错误：{str(e)}")

print("\n测试完成！")