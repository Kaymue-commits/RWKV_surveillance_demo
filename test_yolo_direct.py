import os
import cv2
import numpy as np
from PIL import Image

print("直接测试YOLOv12模型功能...")

try:
    # 直接导入YOLO
    from ultralytics import YOLO
    print("成功导入ultralytics库")
    
    # 模型路径
    MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'yolov12n.pt'))
    print(f"模型路径: {MODEL_PATH}")
    
    # 检查模型文件是否存在
    if not os.path.exists(MODEL_PATH):
        print(f"错误: 找不到模型文件 {MODEL_PATH}")
    else:
        print("模型文件存在，正在加载...")
        
        # 加载模型
        model = YOLO(MODEL_PATH)
        print(f"模型加载成功: {model.model.__class__.__name__}")
        print(f"模型任务: {model.task}")
        print(f"模型类别数量: {len(model.names) if hasattr(model, 'names') else '未知'}")
        
        # 如果有类别名称，显示前10个
        if hasattr(model, 'names'):
            print("模型可识别的类别(前10个):")
            for i, (cls_id, name) in enumerate(model.names.items()):
                if i < 10:
                    print(f"  {cls_id}: {name}")
                else:
                    break
        
        # 创建一个包含常见物体的测试图像（使用COCO数据集中包含的物体）
        # 对于YOLO，我们需要使用它训练过的物体类型
        # 创建一个简单的场景：道路、汽车等
        print("创建测试图像(道路场景)...")
        img = np.ones((480, 640, 3), dtype=np.uint8) * 220  # 浅灰色背景
        
        # 绘制道路
        cv2.rectangle(img, (0, 240), (640, 480), (100, 100, 100), -1)
        
        # 绘制简单的汽车形状（矩形）
        cv2.rectangle(img, (100, 320), (200, 380), (0, 0, 255), -1)
        cv2.rectangle(img, (300, 340), (400, 400), (0, 255, 0), -1)
        
        # 绘制行人（简单的圆形和矩形）
        cv2.circle(img, (500, 380), 20, (255, 0, 0), -1)
        cv2.rectangle(img, (490, 400), (510, 450), (255, 0, 0), -1)
        
        # 保存图像
        img_path = 'test_scene.jpg'
        cv2.imwrite(img_path, img)
        print(f"测试图像已保存到 {img_path}")
        
        # 直接使用模型进行预测
        print("使用模型进行预测...")
        results = model.predict(source=img_path, conf=0.1, iou=0.45, verbose=True)
        
        # 分析结果
        res = results[0]
        print(f"预测结果: {res.__class__.__name__}")
        print(f"检测到的目标数量: {len(res.boxes) if hasattr(res, 'boxes') else 0}")
        
        if hasattr(res, 'boxes') and res.boxes is not None:
            print("检测到的目标详情:")
            for i, box in enumerate(res.boxes):
                if hasattr(box, 'cls') and hasattr(box, 'conf') and hasattr(box, 'xyxy'):
                    cls_id = int(box.cls[0]) if len(box.cls) > 0 else -1
                    conf = float(box.conf[0]) if len(box.conf) > 0 else 0.0
                    xyxy = box.xyxy[0].tolist() if len(box.xyxy) > 0 else [0, 0, 0, 0]
                    
                    # 获取类别名称
                    class_name = model.names.get(cls_id, f'class_{cls_id}') if hasattr(model, 'names') else f'class_{cls_id}'
                    
                    print(f"  目标 {i+1}:")
                    print(f"    类别: {class_name} (ID: {cls_id})")
                    print(f"    置信度: {conf:.2f}")
                    print(f"    坐标: {xyxy}")
        else:
            print("未检测到任何目标")
        
        # 可视化结果
        if hasattr(res, 'plot'):
            try:
                # 尝试绘制结果
                plot_img = res.plot()
                # 保存绘制结果
                result_path = 'detection_result.jpg'
                cv2.imwrite(result_path, plot_img)
                print(f"检测结果图像已保存到 {result_path}")
            except Exception as e:
                print(f"可视化失败: {e}")
        
        # 清理
        if os.path.exists(img_path):
            os.remove(img_path)
            print(f"已删除测试图像 {img_path}")
            
except ImportError:
    print("错误: 无法导入ultralytics库，请确保已安装")
except Exception as e:
    print(f"测试过程中发生错误: {str(e)}")

print("直接测试完成！")