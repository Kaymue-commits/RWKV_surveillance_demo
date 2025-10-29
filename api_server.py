import base64
import io
import os
import time
from typing import List, Optional, Dict, Any

from fastapi import FastAPI
from pydantic import BaseModel
from PIL import Image

# Lazy imports for heavy deps
YOLO = None
np = None
cv2 = None

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="RWKV Project Inference API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'yolov8n.pt'))
model = None
model_task = 'detect'
model_name = None
model_device = 'cpu'


def load_heavy_modules():
    global YOLO, np, cv2
    if YOLO is None:
        try:
            from ultralytics import YOLO as _YOLO
            YOLO = _YOLO
        except Exception as e:
            YOLO = None
    if np is None:
        try:
            import numpy as _np
            np = _np
        except Exception:
            np = None
    if cv2 is None:
        try:
            import cv2 as _cv2
            cv2 = _cv2
        except Exception:
            cv2 = None


def try_load_model():
    global model, model_task, model_name, model_device
    load_heavy_modules()
    if YOLO is None:
        return False, 'ultralytics not installed'
    if not os.path.exists(MODEL_PATH):
        return False, f'model file not found at {MODEL_PATH}'
    try:
        model = YOLO(MODEL_PATH)
        # heuristic: ultralytics model has task attr: 'detect', 'segment', 'pose', etc.
        model_task = getattr(model, 'task', 'detect') or 'detect'
        model_name = os.path.basename(MODEL_PATH)
        try:
            import torch
            model_device = 'cuda' if torch.cuda.is_available() else 'cpu'
            model.to(model_device)
        except Exception:
            model_device = 'cpu'
        return True, 'ok'
    except Exception as e:
        model = None
        return False, f'failed to load model: {e}'


class InferOptions(BaseModel):
    conf: Optional[float] = 0.25
    iou: Optional[float] = 0.45
    task: Optional[str] = 'auto'  # 'auto'|'detect'|'segment'


class InferRequest(BaseModel):
    image: str  # base64 (data URL or raw)
    options: Optional[InferOptions] = None

class VideoInferRequest(BaseModel):
    video: str  # base64 (data URL or raw)
    options: Optional[InferOptions] = None
    fps: Optional[float] = 1.0  # 每秒处理的帧数


class Box(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class Detection(BaseModel):
    box: Box
    conf: float
    cls: int
    label: str


class Mask(BaseModel):
    polygon: Optional[List[List[float]]] = None  # simplified polygon
    bbox: Optional[Box] = None
    conf: Optional[float] = None
    cls: Optional[int] = None
    label: Optional[str] = None


class InferResponse(BaseModel):
    ok: bool
    time_ms: float
    model: Dict[str, Any]
    detections: List[Detection]
    masks: Optional[List[Mask]] = None
    analysis: Dict[str, Any]
    message: Optional[str] = None


def decode_image_to_pil(b64: str) -> Image.Image:
    if b64.startswith('data:image'):
        b64 = b64.split(',', 1)[1]
    raw = base64.b64decode(b64)
    buf = io.BytesIO(raw)
    img = Image.open(buf).convert('RGB')
    return img


@app.on_event('startup')
def _startup():
    global model, model_name, model_task, model_device
    load_heavy_modules()
    if YOLO is None:
        print('[api] ultralytics not installed')
    else:
        try:
            model = YOLO(MODEL_PATH)
            model_task = getattr(model, 'task', 'detect') or 'detect'
            model_name = os.path.basename(MODEL_PATH)
            try:
                import torch
                model_device = 'cuda' if torch.cuda.is_available() else 'cpu'
                model.to(model_device)
            except Exception:
                model_device = 'cpu'
            print(f'[api] model loaded: {model_name}, task={model_task}, device={model_device}')
        except Exception as e:
            model = None
            print(f'[api] model not loaded: {e}')


@app.get('/health')
def health():
    ok = model is not None
    return {
        'ok': ok,
        'model': {
            'name': model_name,
            'task': model_task,
            'device': model_device,
            'path': MODEL_PATH,
        },
        'message': 'ready' if ok else 'model not loaded',
    }


# 关闭事件
@app.on_event('shutdown')
def _shutdown():
    print("[api] server shutdown")


@app.post('/infer', response_model=InferResponse)
def infer(payload: InferRequest):
    global model
    start = time.time()
    if model is None:
        ok, msg = try_load_model()
        if not ok:
            elapsed = (time.time() - start) * 1000
            return InferResponse(
                ok=False,
                time_ms=elapsed,
                model={'name': model_name, 'task': model_task, 'device': model_device},
                detections=[],
                masks=[],
                analysis={'counts': {}, 'total': 0},
                message=f'model not ready: {msg}',
            )

    img = decode_image_to_pil(payload.image)

    # Select task
    task = payload.options.task if payload.options and payload.options.task else 'auto'
    effective_task = model_task if task == 'auto' else task

    try:
        detections: List[Detection] = []
        counts: Dict[str, int] = {}
        masks: List[Mask] = []

        if model is not None:
            try:
                # Run ultralytics inference
                results = model.predict(source=img, conf=(payload.options.conf if payload.options else 0.25), iou=(payload.options.iou if payload.options else 0.45), verbose=False)
                res = results[0]
                classes = res.names if hasattr(res, 'names') else getattr(model, 'names', {})

                if hasattr(res, 'boxes') and res.boxes is not None:
                    # xyxy, conf, cls
                    for b in res.boxes:
                        xyxy = b.xyxy[0].tolist()  # [x1,y1,x2,y2]
                        conf = float(b.conf[0]) if hasattr(b, 'conf') else 0.0
                        cls = int(b.cls[0]) if hasattr(b, 'cls') else -1
                        label = classes.get(cls, str(cls)) if isinstance(classes, dict) else str(cls)
                        detections.append(Detection(box=Box(x1=xyxy[0], y1=xyxy[1], x2=xyxy[2], y2=xyxy[3]), conf=conf, cls=cls, label=label))
                        counts[label] = counts.get(label, 0) + 1

                if effective_task in ('segment',) and hasattr(res, 'masks') and res.masks is not None:
                    try:
                        # res.masks.xy is list of Nx2 polygon per instance
                        for i, poly in enumerate(getattr(res.masks, 'xy', []) or []):
                            poly_list = poly.tolist() if hasattr(poly, 'tolist') else poly
                            label = detections[i].label if i < len(detections) else None
                            cls = detections[i].cls if i < len(detections) else None
                            conf = detections[i].conf if i < len(detections) else None
                            masks.append(Mask(polygon=[[float(x), float(y)] for x, y in poly_list], label=label, cls=cls, conf=conf))
                    except Exception:
                        pass
            except Exception as e:
                # Fallback to lightweight OpenCV contours when ultralytics inference fails
                load_heavy_modules()
                if np is None or cv2 is None:
                    raise e
                arr = np.array(img)[:, :, ::-1]  # RGB->BGR
                gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
                gray = cv2.GaussianBlur(gray, (5, 5), 0)
                edges = cv2.Canny(gray, 60, 120)
                contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                for cnt in contours:
                    x, y, w, h = cv2.boundingRect(cnt)
                    area = w * h
                    if area < 5000:  # filter noise
                        continue
                    detections.append(Detection(box=Box(x1=float(x), y1=float(y), x2=float(x+w), y2=float(y+h)), conf=0.50, cls=0, label='object'))
                    counts['object'] = counts.get('object', 0) + 1
        else:
            # Lightweight fallback using OpenCV contours (if available)
            if np is None or cv2 is None:
                raise RuntimeError('model not loaded and OpenCV/Numpy not available for fallback')
            arr = np.array(img)[:, :, ::-1]  # RGB->BGR
            gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(gray, 60, 120)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in contours:
                x, y, w, h = cv2.boundingRect(cnt)
                area = w * h
                if area < 5000:  # filter noise
                    continue
                detections.append(Detection(box=Box(x1=float(x), y1=float(y), x2=float(x+w), y2=float(y+h)), conf=0.50, cls=0, label='object'))
                counts['object'] = counts.get('object', '0') + 1

        elapsed = (time.time() - start) * 1000
        return InferResponse(
            ok=True,
            time_ms=elapsed,
            model={'name': model_name, 'task': model_task, 'device': model_device},
            detections=detections,
            masks=masks if masks else None,
            analysis={'counts': counts, 'total': sum(counts.values()), 'fps': (1000.0/elapsed if elapsed > 0 else 0.0)},
        )

    except Exception as e:
        elapsed = (time.time() - start) * 1000
        return InferResponse(
            ok=False,
            time_ms=elapsed,
            model={'name': model_name, 'task': model_task, 'device': model_device},
            detections=[],
            masks=[],
            analysis={'counts': {}, 'total': 0},
            message=f'inference error: {e}',
        )


@app.post('/infer/video')
def infer_video(payload: VideoInferRequest):
    """视频处理端点"""
    global model
    start = time.time()
    if model is None:
        ok, msg = try_load_model()
        if not ok:
            elapsed = (time.time() - start) * 1000
            return {
                'ok': False,
                'time_ms': elapsed,
                'message': f'model not ready: {msg}',
            }

    # 确保加载了必要的模块
    load_heavy_modules()
    if np is None or cv2 is None:
        return {
            'ok': False,
            'message': 'OpenCV or NumPy not available',
        }

    try:
        # 解码base64视频数据
        if payload.video.startswith('data:'):
            video_data = payload.video.split(',', 1)[1]
        else:
            video_data = payload.video
        
        # 将base64数据转换为字节
        video_bytes = base64.b64decode(video_data)
        
        # 创建临时内存中的视频
        video_io = io.BytesIO(video_bytes)
        video_io.seek(0)
        
        # 保存为临时文件
        temp_video_path = os.path.join(os.path.dirname(__file__), 'temp_video.mp4')
        with open(temp_video_path, 'wb') as f:
            f.write(video_bytes)
        
        # 打开视频文件
        cap = cv2.VideoCapture(temp_video_path)
        
        # 检查视频是否成功打开
        if not cap.isOpened():
            return {
                'ok': False,
                'message': 'Could not open video file',
            }
        
        # 获取视频信息
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # 计算采样间隔
        sample_interval = max(1, int(fps / payload.fps))
        
        # 初始化结果存储
        frames_results = []
        overall_counts = {}
        
        # 处理视频帧
        frame_count = 0
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # 按指定的帧率采样
            if frame_count % sample_interval == 0:
                # 转换BGR到RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                
                # 进行推理
                try:
                    results = model.predict(source=img, conf=(payload.options.conf if payload.options else 0.25), iou=(payload.options.iou if payload.options else 0.45), verbose=False)
                    res = results[0]
                    classes = res.names if hasattr(res, 'names') else getattr(model, 'names', {})
                    
                    frame_detections = []
                    frame_counts = {}
                    
                    if hasattr(res, 'boxes') and res.boxes is not None:
                        for b in res.boxes:
                            xyxy = b.xyxy[0].tolist()
                            conf = float(b.conf[0]) if hasattr(b, 'conf') else 0.0
                            cls = int(b.cls[0]) if hasattr(b, 'cls') else -1
                            label = classes.get(cls, str(cls)) if isinstance(classes, dict) else str(cls)
                            
                            detection = {
                                'box': {
                                    'x1': xyxy[0],
                                    'y1': xyxy[1],
                                    'x2': xyxy[2],
                                    'y2': xyxy[3]
                                },
                                'conf': conf,
                                'cls': cls,
                                'label': label
                            }
                            frame_detections.append(detection)
                            frame_counts[label] = frame_counts.get(label, 0) + 1
                            overall_counts[label] = overall_counts.get(label, 0) + 1
                    
                    frames_results.append({
                        'frame_idx': frame_count,
                        'detections': frame_detections,
                        'counts': frame_counts
                    })
                except Exception as e:
                    # 单个帧处理失败不影响整个视频
                    frames_results.append({
                        'frame_idx': frame_count,
                        'detections': [],
                        'counts': {},
                        'error': str(e)
                    })
            
            frame_count += 1
        
        # 释放视频捕获
        cap.release()
        
        # 删除临时文件
        try:
            if os.path.exists(temp_video_path):
                os.remove(temp_video_path)
        except:
            pass
        
        elapsed = (time.time() - start) * 1000
        
        return {
            'ok': True,
            'time_ms': elapsed,
            'model': {'name': model_name, 'task': model_task, 'device': model_device},
            'video_info': {
                'fps': fps,
                'total_frames': total_frames,
                'processed_frames': len(frames_results),
                'sample_interval': sample_interval
            },
            'frames_results': frames_results,
            'overall_analysis': {
                'counts': overall_counts,
                'total': sum(overall_counts.values())
            }
        }
    except Exception as e:
        # 清理临时文件
        try:
            temp_video_path = os.path.join(os.path.dirname(__file__), 'temp_video.mp4')
            if os.path.exists(temp_video_path):
                os.remove(temp_video_path)
        except:
            pass
        
        elapsed = (time.time() - start) * 1000
        return {
            'ok': False,
            'time_ms': elapsed,
            'message': f'video processing error: {e}',
        }


if __name__ == '__main__':
    import uvicorn
    uvicorn.run('api_server:app', host='0.0.0.0', port=8080, reload=False)