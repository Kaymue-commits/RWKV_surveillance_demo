import base64
import io
import os
import time
import random
import threading
from datetime import datetime
import json
from typing import List, Optional, Dict, Any, Union
import math

from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from PIL import Image, ImageDraw, ImageFont
import torch
import torch.nn.functional as F

# Lazy imports for heavy deps
YOLO = None
np = None
cv2 = None
RWKV = None
PIPELINE = None
PIPELINE_ARGS = None
VisionEncoder = None
VisionEncoderConfig = None
CLIPImageProcessor = None

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="RWKV Project Inference API", version="0.1.0")

# RWKV模型配置
RWKV_MODEL_CONFIG = {
    "model_path": "RWKV-v7.00/app/modeling_rwkv.py",
    "rwkv_model_file": "rwkv1b5-vitl336p14-577token_mix665k_rwkv.pth",
    "vision_model_file": "rwkv1b5-vitl336p14-577token_mix665k_visual.pth",
    "vision_tower_dir": "openai/clip-vit-large-patch14-336",
    "strategy": "cuda fp16" if torch.cuda.is_available() else "cpu fp32",
    "ctx_limit": 3500
}

# 全局模型变量
rwkv_model = None
rwkv_pipeline = None
visual_encoder = None
image_processor = None
ln0_weight = None
ln0_bias = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
image_cache = {}

# 导入XML处理库
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

# 模拟传感器数据存储
class SensorDataManager:
    def __init__(self):
        # 初始化传感器基础数据
        self.base_data = {
            # 油中溶解气体 - 10种气体类型，精度≤0.1μL/L
            'oil_gas': [
                {"name": "H₂", "value": 22.5, "unit": "μL/L", "status": "正常", "max_normal": 100, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "CH₄", "value": 15.8, "unit": "μL/L", "status": "正常", "max_normal": 100, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "C₂H₂", "value": 0.3, "unit": "μL/L", "status": "正常", "max_normal": 10, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "C₂H₄", "value": 8.2, "unit": "μL/L", "status": "正常", "max_normal": 100, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "C₂H₆", "value": 5.6, "unit": "μL/L", "status": "正常", "max_normal": 100, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "CO", "value": 45.2, "unit": "μL/L", "status": "正常", "max_normal": 150, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "CO₂", "value": 120.8, "unit": "μL/L", "status": "正常", "max_normal": 200, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "O₂", "value": 35.4, "unit": "μL/L", "status": "正常", "max_normal": 100, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "N₂", "value": 52.1, "unit": "μL/L", "status": "正常", "max_normal": 100, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
                {"name": "H₂O", "value": 8.7, "unit": "μL/L", "status": "正常", "max_normal": 50, "min_normal": 0, "precision": 0.1, "update_cycle": 3600},
            ],
            # 油位 - 范围0~100%，精度±1% FS
            'oil_level': {"value": 68.5, "unit": "%", "min_normal": 20, "max_normal": 90, "min_range": 0, "max_range": 100, "precision": 1, "update_cycle": 300, "signal_type": "4~20mA/RS485"},
            # 油温 - 范围-20℃~100℃，精度±0.5℃，更新周期≤1分钟
            'oil_temperature': {"value": 42.3, "unit": "℃", "min_normal": -20, "max_normal": 80, "min_range": -20, "max_range": 100, "precision": 0.5, "update_cycle": 60},
            # SF₆浓度 - 范围0~1000ppm，精度±5ppm，更新周期≤10分钟
            'sf6_concentration': {"value": 35, "unit": "ppm", "min_normal": 0, "max_normal": 100, "min_range": 0, "max_range": 1000, "precision": 5, "update_cycle": 600},
            # 环境温湿度
            'environment': {
                "temperature": {"value": 25.8, "unit": "℃", "min_normal": 10, "max_normal": 35, "min_range": -40, "max_range": 70, "precision": 0.3, "update_cycle": 300},
                "humidity": {"value": 62.3, "unit": "% RH", "min_normal": 30, "max_normal": 80, "min_range": 0, "max_range": 100, "precision": 3, "update_cycle": 300}
            },
            # 绕组温度 - 范围0~150℃，精度±1℃，支持历史曲线存储
            'winding_temperature': {"value": 58.6, "unit": "℃", "min_normal": 0, "max_normal": 100, "min_range": 0, "max_range": 150, "precision": 1, "update_cycle": 60, "support_history": True},
            # 铁芯温度 - 范围0~120℃，精度±1℃，更新周期≤1分钟
            'core_temperature': {"value": 52.1, "unit": "℃", "min_normal": 0, "max_normal": 90, "min_range": 0, "max_range": 120, "precision": 1, "update_cycle": 60},
            # 接头温度 - 范围-20℃~150℃，精度±2℃，支持超温预警
            'joint_temperature': {"value": 48.3, "unit": "℃", "min_normal": -20, "max_normal": 95, "min_range": -20, "max_range": 150, "precision": 2, "update_cycle": 60, "support_alert": True},
            # SF₆气室压力 - 范围0.1~0.8MPa，精度±0.01MPa，更新周期≤10分钟
            'sf6_pressure': {"value": 0.45, "unit": "MPa", "min_normal": 0.3, "max_normal": 0.6, "min_range": 0.1, "max_range": 0.8, "precision": 0.01, "update_cycle": 600},
            # 油压 - 范围0~1.6MPa，精度±0.02MPa，更新周期≤1分钟
            'oil_pressure': {"value": 0.82, "unit": "MPa", "min_normal": 0.5, "max_normal": 1.2, "min_range": 0, "max_range": 1.6, "precision": 0.02, "update_cycle": 60}
        }
        
        # 上次更新时间
        self.last_update = time.time()
        
        # 数据更新计数器，用于模拟不同的更新周期
        self.update_counters = {}
        
        # 历史数据存储（保存最近3个月）
        self.history_data = {}
        
        # 初始化更新计数器
        self._init_update_counters()
        
        # 数据质量评估参数
        self.data_quality_params = {
            'completeness': 1.0,  # 数据完整性
            'accuracy': 0.98,     # 数据准确性
            'consistency': 0.95,  # 数据一致性
            'timeliness': 0.99    # 数据及时性
        }
    
    def _init_update_counters(self):
        """初始化更新计数器"""
        for key in self.base_data:
            if key == 'environment':
                self.update_counters['environment_temperature'] = 0
                self.update_counters['environment_humidity'] = 0
            else:
                self.update_counters[key] = 0
        
    def _update_oil_gas(self):
        """更新油中溶解气体数据"""
        for gas in self.base_data['oil_gas']:
            # 根据精度控制波动范围
            precision = gas.get('precision', 0.1)
            fluctuation = (random.random() - 0.5) * (precision * 2)
            new_value = gas['value'] + fluctuation
            
            # 限制在测量范围内
            min_range = gas.get('min_range', 0)
            max_range = gas.get('max_range', 200)
            gas['value'] = max(min_range, min(max_range, round(new_value, 1)))
            
            # 更新状态
            if gas['value'] < gas['min_normal']:
                gas['status'] = '偏低'
            elif gas['value'] > gas['max_normal']:
                gas['status'] = '偏高'
            else:
                gas['status'] = '正常'
    
    def _update_single_param(self, param_key, base_value, precision, min_range, max_range):
        """更新单个参数的值"""
        fluctuation = (random.random() - 0.5) * (precision * 2)
        new_value = base_value + fluctuation
        return max(min_range, min(max_range, round(new_value, 2)))
    
    def update_data(self):
        """更新传感器数据，添加随机波动，遵循不同的更新周期"""
        current_time = time.time()
        update_interval = 1  # 基础更新间隔（秒）
        
        # 检查是否需要更新油中溶解气体数据（≤1小时）
        if self.update_counters['oil_gas'] % 3600 <= update_interval:
            self._update_oil_gas()
        
        # 更新油位数据
        if self.update_counters['oil_level'] % 300 <= update_interval:
            oil_level = self.base_data['oil_level']
            oil_level['value'] = self._update_single_param(
                'oil_level', 
                oil_level['value'], 
                oil_level['precision'] / 10,  # 小幅度波动
                oil_level['min_range'], 
                oil_level['max_range']
            )
        
        # 更新油温数据（≤1分钟）
        if self.update_counters['oil_temperature'] % 60 <= update_interval:
            oil_temp = self.base_data['oil_temperature']
            oil_temp['value'] = self._update_single_param(
                'oil_temperature', 
                oil_temp['value'], 
                oil_temp['precision'] / 2,  # 小幅度波动
                oil_temp['min_range'], 
                oil_temp['max_range']
            )
        
        # 更新SF₆浓度数据（≤10分钟）
        if self.update_counters['sf6_concentration'] % 600 <= update_interval:
            sf6 = self.base_data['sf6_concentration']
            sf6['value'] = int(self._update_single_param(
                'sf6_concentration', 
                sf6['value'], 
                sf6['precision'] / 2, 
                sf6['min_range'], 
                sf6['max_range']
            ))
        
        # 更新环境温湿度数据（≤5分钟）
        if self.update_counters['environment_temperature'] % 300 <= update_interval:
            temp = self.base_data['environment']['temperature']
            temp['value'] = self._update_single_param(
                'environment_temperature', 
                temp['value'], 
                temp['precision'] / 2, 
                temp['min_range'], 
                temp['max_range']
            )
        
        if self.update_counters['environment_humidity'] % 300 <= update_interval:
            humidity = self.base_data['environment']['humidity']
            humidity['value'] = self._update_single_param(
                'environment_humidity', 
                humidity['value'], 
                humidity['precision'] / 2, 
                humidity['min_range'], 
                humidity['max_range']
            )
        
        # 更新温度数据（≤1分钟）
        for temp_key in ['winding_temperature', 'core_temperature', 'joint_temperature']:
            if self.update_counters[temp_key] % 60 <= update_interval:
                temp = self.base_data[temp_key]
                temp['value'] = self._update_single_param(
                    temp_key, 
                    temp['value'], 
                    temp['precision'] / 2, 
                    temp['min_range'], 
                    temp['max_range']
                )
                
                # 对于接头温度，模拟超温预警
                if temp_key == 'joint_temperature' and temp['value'] > 95:
                    temp['alert'] = True
                    temp['alert_message'] = f'接头温度过高: {temp["value"]}℃'
        
        # 更新压力数据
        # SF₆气室压力（≤10分钟）
        if self.update_counters['sf6_pressure'] % 600 <= update_interval:
            pressure = self.base_data['sf6_pressure']
            pressure['value'] = self._update_single_param(
                'sf6_pressure', 
                pressure['value'], 
                pressure['precision'] / 2, 
                pressure['min_range'], 
                pressure['max_range']
            )
        
        # 油压（≤1分钟）
        if self.update_counters['oil_pressure'] % 60 <= update_interval:
            pressure = self.base_data['oil_pressure']
            pressure['value'] = self._update_single_param(
                'oil_pressure', 
                pressure['value'], 
                pressure['precision'] / 2, 
                pressure['min_range'], 
                pressure['max_range']
            )
        
        # 更新计数器
        for key in self.update_counters:
            self.update_counters[key] += 1
        
        # 保存历史数据
        self._save_history_data()
        
        self.last_update = current_time
        
        # 更新数据质量评估
        self._update_data_quality()
    
    def _save_history_data(self):
        """保存历史数据"""
        timestamp = datetime.now()
        
        # 只保存需要历史记录的参数
        for key in ['winding_temperature']:
            if key in self.base_data and self.base_data[key].get('support_history', False):
                if key not in self.history_data:
                    self.history_data[key] = []
                
                # 添加当前数据到历史记录
                self.history_data[key].append({
                    'timestamp': timestamp.isoformat(),
                    'value': self.base_data[key]['value'],
                    'status': self.base_data[key].get('status', 'normal')
                })
                
                # 保留最近3个月的数据（假设每分钟更新一次）
                three_months_ago = timestamp - timedelta(days=90)
                self.history_data[key] = [
                    record for record in self.history_data[key] 
                    if datetime.fromisoformat(record['timestamp']) > three_months_ago
                ]
    
    def _update_data_quality(self):
        """更新数据质量评估"""
        # 模拟数据质量波动
        for param in self.data_quality_params:
            fluctuation = (random.random() - 0.5) * 0.005
            self.data_quality_params[param] = max(0.8, min(1.0, self.data_quality_params[param] + fluctuation))
    
    def get_data_quality(self):
        """获取数据质量评估结果"""
        return self.data_quality_params
    
    def convert_to_xml(self, data):
        """将JSON数据转换为XML格式"""
        root = ET.Element('SensorData')
        
        # 添加元数据
        metadata = ET.SubElement(root, 'Metadata')
        ET.SubElement(metadata, 'Timestamp').text = data['timestamp']
        ET.SubElement(metadata, 'Protocol').text = data['protocol']
        ET.SubElement(metadata, 'Format').text = 'XML'
        
        # 添加数据质量评估
        quality = ET.SubElement(root, 'DataQuality')
        for param, value in self.get_data_quality().items():
            ET.SubElement(quality, param.capitalize()).text = f"{value:.3f}"
        
        # 添加传感器数据
        data_elem = ET.SubElement(root, 'Data')
        
        # 递归转换数据
        def _convert_dict_to_xml(parent, dict_data, parent_key=None):
            if isinstance(dict_data, dict):
                for key, value in dict_data.items():
                    if isinstance(value, dict):
                        elem = ET.SubElement(parent, key)
                        _convert_dict_to_xml(elem, value, key)
                    elif isinstance(value, list):
                        elem = ET.SubElement(parent, key)
                        for item in value:
                            if isinstance(item, dict):
                                item_elem = ET.SubElement(elem, 'Item')
                                _convert_dict_to_xml(item_elem, item)
                    else:
                        ET.SubElement(parent, key).text = str(value)
            
        _convert_dict_to_xml(data_elem, data['data'])
        
        # 格式化XML
        xml_string = ET.tostring(root, encoding='unicode', method='xml')
        return xml_string
    
    def _add_status_to_data(self, data):
        """为数据项添加状态信息"""
        # 处理油中溶解气体
        if 'oil_gas' in data:
            for gas in data['oil_gas']:
                if gas['value'] < gas['min_normal']:
                    gas['status'] = 'abnormal_low'
                elif gas['value'] > gas['max_normal']:
                    gas['status'] = 'abnormal_high'
                else:
                    gas['status'] = 'normal'
        
        # 处理单一参数
        for param in ['oil_level', 'oil_temperature', 'sf6_concentration', 
                     'sf6_pressure', 'oil_pressure', 'winding_temperature', 
                     'core_temperature', 'joint_temperature']:
            if param in data and isinstance(data[param], dict):
                if 'min_normal' in data[param] and 'max_normal' in data[param]:
                    if data[param]['value'] < data[param]['min_normal']:
                        data[param]['status'] = 'abnormal_low'
                    elif data[param]['value'] > data[param]['max_normal']:
                        data[param]['status'] = 'abnormal_high'
                    else:
                        data[param]['status'] = 'normal'
        
        # 处理环境数据
        if 'environment' in data:
            for env_param in ['temperature', 'humidity']:
                if env_param in data['environment']:
                    param = data['environment'][env_param]
                    if param['value'] < param['min_normal']:
                        param['status'] = 'abnormal_low'
                    elif param['value'] > param['max_normal']:
                        param['status'] = 'abnormal_high'
                    else:
                        param['status'] = 'normal'
        
        return data
    
    def _check_for_anomalies(self):
        """检查异常工况，返回异常列表"""
        anomalies = []
        
        # 检查绕组温度过高
        if self.base_data['winding_temperature']['value'] > 100:
            anomalies.append({
                'type': 'temperature_anomaly',
                'sensor': 'winding_temperature',
                'value': self.base_data['winding_temperature']['value'],
                'threshold': 100,
                'level': 'high'
            })
        
        # 检查SF₆浓度异常
        if self.base_data['sf6_concentration']['value'] > 100:
            anomalies.append({
                'type': 'concentration_anomaly',
                'sensor': 'sf6_concentration',
                'value': self.base_data['sf6_concentration']['value'],
                'threshold': 100,
                'level': 'medium'
            })
        
        # 检查C₂H₂气体含量（通常是放电的重要指标）
        for gas in self.base_data['oil_gas']:
            if gas['name'] == 'C₂H₂' and gas['value'] > 5:
                anomalies.append({
                    'type': 'gas_anomaly',
                    'sensor': 'C₂H₂',
                    'value': gas['value'],
                    'threshold': 5,
                    'level': 'high'
                })
        
        return anomalies
    
    def get_data(self, data_type=None, format_type='json', protocol='mqtt'):
        """获取传感器数据，可选择特定类型、格式和协议
        
        Args:
            data_type: 数据类型，None表示所有数据
            format_type: 数据格式，'json'或'xml'
            protocol: 传输协议，'mqtt'或'modbus'
        """
        # 检查是否需要更新数据
        # 高频模式检测（检测到异常时1秒更新一次）
        anomalies = self._check_for_anomalies()
        if anomalies:
            update_interval = 1  # 高频模式
        else:
            update_interval = 5  # 标准模式
        
        if time.time() - self.last_update > update_interval:
            self.update_data()
        
        # 生成精确到毫秒的时间戳
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        
        result = {
            'timestamp': timestamp,
            'protocol': protocol.upper(),
            'format': format_type.upper(),
            'update_frequency': 'high' if anomalies else 'standard',
            'anomaly_count': len(anomalies)
        }
        
        # 准备数据
        if data_type is None:
            # 返回所有数据
            result['data'] = self._add_status_to_data(self.base_data.copy())
        elif data_type == 'gas':
            # 返回所有气体相关数据
            result['data'] = {
                'oil_gas': self.base_data['oil_gas'],
                'sf6_concentration': self.base_data['sf6_concentration']
            }
        elif data_type == 'temperature':
            # 返回所有温度相关数据
            result['data'] = {
                'oil_temperature': self.base_data['oil_temperature'],
                'winding_temperature': self.base_data['winding_temperature'],
                'core_temperature': self.base_data['core_temperature'],
                'joint_temperature': self.base_data['joint_temperature'],
                'environment_temperature': self.base_data['environment']['temperature']
            }
        elif data_type == 'pressure':
            # 返回所有压力相关数据
            result['data'] = {
                'sf6_pressure': self.base_data['sf6_pressure'],
                'oil_pressure': self.base_data['oil_pressure']
            }
        elif data_type in self.base_data:
            # 返回特定类型的数据
            result['data'] = {data_type: self.base_data[data_type]}
        else:
            raise ValueError(f"Unknown data type: {data_type}")
        
        # 为所有数据项添加状态
        result['data'] = self._add_status_to_data(result['data'])
        
        # 添加异常信息
        if anomalies:
            result['anomalies'] = anomalies
            result['action'] = 'switched_to_high_frequency_mode'
        
        # 添加数据质量评估
        result['data_quality'] = self.get_data_quality()
        
        # 根据格式要求返回数据
        if format_type.lower() == 'xml':
            return self.convert_to_xml(result)
        else:
            return result
    
    def get_history_data(self, param_name, days=7):
        """获取历史数据
        
        Args:
            param_name: 参数名称
            days: 查询天数
        """
        if param_name not in self.history_data:
            return []
        
        # 过滤指定天数内的数据
        cutoff_time = datetime.now() - timedelta(days=days)
        filtered_data = [
            record for record in self.history_data[param_name]
            if datetime.fromisoformat(record['timestamp']) > cutoff_time
        ]
        
        return filtered_data

# 创建传感器数据管理器实例
sensor_manager = SensorDataManager()

# 添加响应模型支持
from fastapi.responses import JSONResponse, Response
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

def load_rwkv_modules():
    """加载RWKV模型和相关组件"""
    global RWKV, PIPELINE, PIPELINE_ARGS, VisionEncoder, VisionEncoderConfig, CLIPImageProcessor
    global rwkv_model, rwkv_pipeline, visual_encoder, image_processor, ln0_weight, ln0_bias
    
    if RWKV is None:
        try:
            # 设置环境变量
            os.environ["RWKV_JIT_ON"] = '1'
            os.environ["RWKV_CUDA_ON"] = '1' if torch.cuda.is_available() else '0'
            
            # 导入RWKV相关模块
            import sys
            sys.path.append(os.path.join(os.path.dirname(__file__), 'RWKV-v7.00', 'app'))
            from modeling_rwkv import RWKV
            from rwkv.utils import PIPELINE, PIPELINE_ARGS
            from modeling_vision import VisionEncoder, VisionEncoderConfig
            from transformers import CLIPImageProcessor
            from huggingface_hub import hf_hub_download
            
            print("Imported RWKV modules successfully")
            
            # 加载模型
            try:
                # 尝试从Hugging Face下载模型
                model_path = hf_hub_download(repo_id="howard-hou/visualrwkv-5", filename=RWKV_MODEL_CONFIG["rwkv_model_file"])
                vision_path = hf_hub_download(repo_id="howard-hou/visualrwkv-5", filename=RWKV_MODEL_CONFIG["vision_model_file"])
                
                # 初始化RWKV模型
                rwkv_model = RWKV(model=model_path, strategy=RWKV_MODEL_CONFIG["strategy"])
                rwkv_pipeline = PIPELINE(rwkv_model, "rwkv_vocab_v20230424")
                
                # 初始化视觉编码器
                config = VisionEncoderConfig(
                    n_embd=rwkv_model.args.n_embd,
                    vision_tower_dir=RWKV_MODEL_CONFIG["vision_tower_dir"],
                    grid_size=-1
                )
                visual_encoder = VisionEncoder(config)
                vision_state_dict = torch.load(vision_path, map_location='cpu')
                visual_encoder.load_state_dict(vision_state_dict, strict=False)
                visual_encoder = visual_encoder.to(device)
                
                # 初始化图像处理器
                image_processor = CLIPImageProcessor.from_pretrained(RWKV_MODEL_CONFIG["vision_tower_dir"])
                
                # 获取层归一化参数
                ln0_weight = rwkv_model.w['blocks.0.ln0.weight'].to(torch.float32).to(device)
                ln0_bias = rwkv_model.w['blocks.0.ln0.bias'].to(torch.float32).to(device)
                
                print("RWKV model loaded successfully")
                return True
            except Exception as model_error:
                print(f"Failed to load RWKV model: {model_error}")
                return False
            
        except Exception as import_error:
            print(f"Failed to import RWKV modules: {import_error}")
            return False
    return True


def pil_image_to_base64(pil_image):
    """将PIL图像转换为base64编码字符串"""
    buffered = io.BytesIO()
    pil_image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

def compute_image_state(image):
    """计算图像的特征状态"""
    global image_cache, visual_encoder, image_processor, ln0_weight, ln0_bias
    
    base64_image = pil_image_to_base64(image)
    if base64_image in image_cache:
        return image_cache[base64_image]
    
    try:
        # 处理图像
        image_tensor = image_processor(images=image.convert('RGB'), return_tensors='pt')['pixel_values']
        image_tensor = image_tensor.to(device)
        
        # 获取图像特征
        image_features = visual_encoder.encode_images(image_tensor.unsqueeze(0)).squeeze(0)
        
        # 应用层归一化
        image_features = F.layer_norm(image_features,
                                    (image_features.shape[-1],),
                                    weight=ln0_weight,
                                    bias=ln0_bias)
        
        # 计算图像状态
        _, image_state = rwkv_model.forward(embs=image_features, state=None)
        
        # 缓存结果
        image_cache[base64_image] = image_state
        return image_state
    except Exception as e:
        print(f"Error computing image state: {e}")
        raise

def generate_prompt(instruction):
    """生成提示词格式"""
    instruction = instruction.strip().replace('\r\n','\n').replace('\n\n','\n')
    return f"\n{instruction}\n\nAssistant:"

def analyze_image_with_rwkv(image, prompt="详细分析这张图片中可能存在的故障或异常情况"):
    """使用RWKV模型分析图像"""
    global rwkv_model, rwkv_pipeline
    
    try:
        # 计算图像状态
        image_state = compute_image_state(image)
        
        # 生成提示词
        input_text = generate_prompt(prompt)
        
        # 编码输入文本
        input_ids = rwkv_pipeline.encode(input_text)[-RWKV_MODEL_CONFIG["ctx_limit"]:]
        
        # 初始前向传播
        out, state = rwkv_model.forward(tokens=input_ids, state=image_state)
        
        # 生成回答
        all_tokens = []
        occurrence = {}
        max_tokens = 200
        temperature = 0.2
        top_p = 0.3
        
        for i in range(max_tokens):
            # 应用重复惩罚
            for n in occurrence:
                out[n] -= (0.0 + occurrence[n] * 1.0)
            
            # 采样下一个token
            token = rwkv_pipeline.sample_logits(out, temperature=temperature, top_p=top_p)
            
            # 停止条件
            if token in [0, 261]:
                break
            
            all_tokens.append(token)
            
            # 更新重复计数
            for xxx in occurrence:
                occurrence[xxx] *= 0.996        
            if token not in occurrence:
                occurrence[token] = 1
            else:
                occurrence[token] += 1
            
            # 继续生成
            input_ids = [token]
            out, state = rwkv_model.forward(tokens=input_ids, state=state)
        
        # 解码结果
        result = rwkv_pipeline.decode(all_tokens)
        return result
        
    except Exception as e:
        print(f"Error analyzing image with RWKV: {e}")
        raise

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
    use_rwkv: bool = False  # 是否使用RWKV模型进行分析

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
    rwkv_analysis: Optional[str] = None  # RWKV分析结果


class RWKVImageAnalyzeRequest(BaseModel):
    image_base64: Optional[str] = None
    image_path: Optional[str] = None
    prompt: str = "详细分析这张图片中可能存在的故障或异常情况"

class RWKVImageAnalyzeResponse(BaseModel):
    analysis_result: str
    processing_time: float
    model_used: str = "RWKV-v7.00"
    image_info: Dict[str, Any]

class DataFusionRequest(BaseModel):
    image_base64: Optional[str] = None
    image_path: Optional[str] = None
    sensor_ids: List[str] = []
    fusion_method: str = "hybrid"
    include_rwkv_analysis: bool = True
    time_sync_mode: str = "ntp"
    spatial_coordinate_system: str = "cartesian"
    enable_time_offset_correction: bool = True
    enable_coordinate_transform: bool = True

class DataFusionResponse(BaseModel):
    ok: bool = True
    fusion_result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    time_ms: float = 0

class TimeAlignmentResult(BaseModel):
    time_deviation: float
    sync_quality: float
    sync_status: str
    alignment_method: str

class SpatialAlignmentResult(BaseModel):
    coordinates: Dict[str, float]
    spatial_accuracy: float
    spatial_status: str
    coordinate_system: str

class DataCorrelationResult(BaseModel):
    correlation_score: float
    correlation_status: str
    correlated_data: List[Dict]

class ImageGenerationRequest(BaseModel):
    transformer_type: str = "oil-immersed"
    phase: str = "overall"
    image_type: List[str] = ["visible", "infrared"]
    include_sensor_data: bool = True
    resolution: str = "800x600"
    condition: str = "normal"

class ImageGenerationResponse(BaseModel):
    ok: bool
    images: Dict[str, str]
    processing_time: float
    sensor_data: Optional[Dict[str, Any]] = None
    image_info: Dict[str, Any]


def decode_image_to_pil(b64: str) -> Image.Image:
    if b64.startswith('data:image'):
        b64 = b64.split(',', 1)[1]
    raw = base64.b64decode(b64)
    buf = io.BytesIO(raw)
    img = Image.open(buf).convert('RGB')
    return img

def generate_visible_transformer_image(width=800, height=600, phase="overall", transformer_type="oil-immersed"):
    """
    生成变压器的可见光图像
    """
    # 创建空白图像
    img = Image.new('RGB', (width, height), color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    
    # 绘制基本变压器形状
    if transformer_type == "oil-immersed":
        # 油箱
        tank_width = int(width * 0.6)
        tank_height = int(height * 0.4)
        tank_x = (width - tank_width) // 2
        tank_y = height - int(height * 0.6)
        
        draw.rectangle([(tank_x, tank_y), (tank_x + tank_width, tank_y + tank_height)], 
                      fill=(120, 120, 120), outline=(80, 80, 80), width=2)
        
        # 散热片
        fin_height = int(tank_height * 0.8)
        fin_width = 5
        gap = 10
        fin_count = 8
        
        # 左侧散热片
        left_start_x = tank_x - (fin_count * (fin_width + gap)) - 10
        for i in range(fin_count):
            x = left_start_x + i * (fin_width + gap)
            draw.rectangle([(x, tank_y + (tank_height - fin_height) // 2), 
                           (x + fin_width, tank_y + (tank_height + fin_height) // 2)], 
                          fill=(100, 100, 100), outline=(70, 70, 70))
        
        # 右侧散热片
        right_start_x = tank_x + tank_width + 10
        for i in range(fin_count):
            x = right_start_x + i * (fin_width + gap)
            draw.rectangle([(x, tank_y + (tank_height - fin_height) // 2), 
                           (x + fin_width, tank_y + (tank_height + fin_height) // 2)], 
                          fill=(100, 100, 100), outline=(70, 70, 70))
        
        # 油枕
        conservator_width = int(tank_width * 0.4)
        conservator_height = int(height * 0.1)
        conservator_x = (width - conservator_width) // 2
        conservator_y = tank_y - conservator_height - 10
        
        draw.rectangle([(conservator_x, conservator_y), 
                       (conservator_x + conservator_width, conservator_y + conservator_height)], 
                      fill=(140, 140, 140), outline=(90, 90, 90), width=2)
        
        # 连接管
        pipe_width = 10
        pipe_x = (width - pipe_width) // 2
        draw.rectangle([(pipe_x, tank_y), (pipe_x + pipe_width, conservator_y + conservator_height)], 
                      fill=(120, 120, 120), outline=(80, 80, 80))
        
        # 根据相位绘制套管
        if phase == "overall" or phase == "A":
            # A相套管
            bushing_x = width // 2 - int(tank_width * 0.25)
            bushing_y = conservator_y - int(height * 0.15)
            draw.rectangle([(bushing_x - 10, bushing_y), (bushing_x + 10, conservator_y)], 
                          fill=(200, 200, 200), outline=(150, 150, 150), width=2)
            draw.ellipse([(bushing_x - 15, bushing_y - 15), (bushing_x + 15, bushing_y + 15)], 
                        fill=(220, 220, 220), outline=(180, 180, 180))
            
        if phase == "overall" or phase == "B":
            # B相套管
            bushing_x = width // 2
            bushing_y = conservator_y - int(height * 0.15)
            draw.rectangle([(bushing_x - 10, bushing_y), (bushing_x + 10, conservator_y)], 
                          fill=(200, 200, 200), outline=(150, 150, 150), width=2)
            draw.ellipse([(bushing_x - 15, bushing_y - 15), (bushing_x + 15, bushing_y + 15)], 
                        fill=(220, 220, 220), outline=(180, 180, 180))
            
        if phase == "overall" or phase == "C":
            # C相套管
            bushing_x = width // 2 + int(tank_width * 0.25)
            bushing_y = conservator_y - int(height * 0.15)
            draw.rectangle([(bushing_x - 10, bushing_y), (bushing_x + 10, conservator_y)], 
                          fill=(200, 200, 200), outline=(150, 150, 150), width=2)
            draw.ellipse([(bushing_x - 15, bushing_y - 15), (bushing_x + 15, bushing_y + 15)], 
                        fill=(220, 220, 220), outline=(180, 180, 180))
    
    # 添加标签
    try:
        draw.text((10, 10), f"{phase}相变压器可见光图像", fill=(0, 0, 0))
    except Exception:
        pass
    
    return img

def generate_infrared_transformer_image(width=800, height=600, phase="overall", transformer_type="oil-immersed", condition="normal"):
    """
    生成变压器的红外图像
    """
    # 创建黑色背景图像
    img = Image.new('RGB', (width, height), color=(0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 根据不同状态设置温度分布
    if condition == "normal":
        # 正常状态温度分布
        base_temp = 40
        max_temp = 70
    elif condition == "warning":
        # 警告状态温度分布
        base_temp = 60
        max_temp = 90
    elif condition == "error":
        # 错误状态温度分布
        base_temp = 80
        max_temp = 120
    else:
        base_temp = 40
        max_temp = 70
    
    # 绘制基本变压器形状
    if transformer_type == "oil-immersed":
        # 油箱
        tank_width = int(width * 0.6)
        tank_height = int(height * 0.4)
        tank_x = (width - tank_width) // 2
        tank_y = height - int(height * 0.6)
        
        # 油箱温度较低
        tank_temp = base_temp
        tank_color = temp_to_color(tank_temp, base_temp, max_temp)
        draw.rectangle([(tank_x, tank_y), (tank_x + tank_width, tank_y + tank_height)], 
                      fill=tank_color, outline=(10, 10, 10), width=2)
        
        # 散热片温度稍高
        fin_height = int(tank_height * 0.8)
        fin_width = 5
        gap = 10
        fin_count = 8
        fin_temp = base_temp + 5
        fin_color = temp_to_color(fin_temp, base_temp, max_temp)
        
        # 左侧散热片
        left_start_x = tank_x - (fin_count * (fin_width + gap)) - 10
        for i in range(fin_count):
            x = left_start_x + i * (fin_width + gap)
            draw.rectangle([(x, tank_y + (tank_height - fin_height) // 2), 
                           (x + fin_width, tank_y + (tank_height + fin_height) // 2)], 
                          fill=fin_color, outline=(10, 10, 10))
        
        # 右侧散热片
        right_start_x = tank_x + tank_width + 10
        for i in range(fin_count):
            x = right_start_x + i * (fin_width + gap)
            draw.rectangle([(x, tank_y + (tank_height - fin_height) // 2), 
                           (x + fin_width, tank_y + (tank_height + fin_height) // 2)], 
                          fill=fin_color, outline=(10, 10, 10))
        
        # 油枕温度较低
        conservator_width = int(tank_width * 0.4)
        conservator_height = int(height * 0.1)
        conservator_x = (width - conservator_width) // 2
        conservator_y = tank_y - conservator_height - 10
        conservator_temp = base_temp - 5
        conservator_color = temp_to_color(conservator_temp, base_temp, max_temp)
        
        draw.rectangle([(conservator_x, conservator_y), 
                       (conservator_x + conservator_width, conservator_y + conservator_height)], 
                      fill=conservator_color, outline=(10, 10, 10), width=2)
        
        # 连接管
        pipe_width = 10
        pipe_x = (width - pipe_width) // 2
        pipe_temp = base_temp + 3
        pipe_color = temp_to_color(pipe_temp, base_temp, max_temp)
        
        draw.rectangle([(pipe_x, tank_y), (pipe_x + pipe_width, conservator_y + conservator_height)], 
                      fill=pipe_color, outline=(10, 10, 10))
        
        # 根据相位绘制套管（套管通常温度较高）
        if phase == "overall" or phase == "A":
            # A相套管
            bushing_x = width // 2 - int(tank_width * 0.25)
            bushing_y = conservator_y - int(height * 0.15)
            bushing_temp = base_temp + 20 + (5 if condition == "warning" else 10 if condition == "error" else 0)
            bushing_color = temp_to_color(bushing_temp, base_temp, max_temp)
            
            draw.rectangle([(bushing_x - 10, bushing_y), (bushing_x + 10, conservator_y)], 
                          fill=bushing_color, outline=(30, 30, 30), width=2)
            draw.ellipse([(bushing_x - 15, bushing_y - 15), (bushing_x + 15, bushing_y + 15)], 
                        fill=bushing_color, outline=(30, 30, 30))
            
            # 标注温度
            try:
                draw.text((bushing_x - 20, bushing_y - 25), f"{bushing_temp}°C", fill=(255, 255, 255))
            except Exception:
                pass
        
        if phase == "overall" or phase == "B":
            # B相套管
            bushing_x = width // 2
            bushing_y = conservator_y - int(height * 0.15)
            bushing_temp = base_temp + 25 + (8 if condition == "warning" else 15 if condition == "error" else 0)
            bushing_color = temp_to_color(bushing_temp, base_temp, max_temp)
            
            draw.rectangle([(bushing_x - 10, bushing_y), (bushing_x + 10, conservator_y)], 
                          fill=bushing_color, outline=(30, 30, 30), width=2)
            draw.ellipse([(bushing_x - 15, bushing_y - 15), (bushing_x + 15, bushing_y + 15)], 
                        fill=bushing_color, outline=(30, 30, 30))
            
            # 标注温度
            try:
                draw.text((bushing_x - 20, bushing_y - 25), f"{bushing_temp}°C", fill=(255, 255, 255))
            except Exception:
                pass
        
        if phase == "overall" or phase == "C":
            # C相套管
            bushing_x = width // 2 + int(tank_width * 0.25)
            bushing_y = conservator_y - int(height * 0.15)
            bushing_temp = base_temp + 22 + (6 if condition == "warning" else 12 if condition == "error" else 0)
            bushing_color = temp_to_color(bushing_temp, base_temp, max_temp)
            
            draw.rectangle([(bushing_x - 10, bushing_y), (bushing_x + 10, conservator_y)], 
                          fill=bushing_color, outline=(30, 30, 30), width=2)
            draw.ellipse([(bushing_x - 15, bushing_y - 15), (bushing_x + 15, bushing_y + 15)], 
                        fill=bushing_color, outline=(30, 30, 30))
            
            # 标注温度
            try:
                draw.text((bushing_x - 20, bushing_y - 25), f"{bushing_temp}°C", fill=(255, 255, 255))
            except Exception:
                pass
    
    # 添加温度图例
    legend_width = 150
    legend_height = 20
    legend_x = width - legend_width - 20
    legend_y = height - legend_height - 20
    
    # 绘制温度渐变条
    for i in range(legend_width):
        temp = base_temp + (i / legend_width) * (max_temp - base_temp)
        color = temp_to_color(temp, base_temp, max_temp)
        draw.line([(legend_x + i, legend_y), (legend_x + i, legend_y + legend_height)], fill=color)
    
    # 标注温度范围
    try:
        draw.text((legend_x, legend_y - 15), f"{base_temp}°C", fill=(255, 255, 255))
        draw.text((legend_x + legend_width - 30, legend_y - 15), f"{max_temp}°C", fill=(255, 255, 255))
    except Exception:
        pass
    
    return img

def temp_to_color(temp, min_temp, max_temp):
    """
    根据温度值生成红外图像对应的颜色
    使用从蓝色（冷）到红色（热）的渐变
    """
    # 确保温度在范围内
    temp = max(min_temp, min(temp, max_temp))
    
    # 归一化温度值到[0,1]
    norm_temp = (temp - min_temp) / (max_temp - min_temp)
    
    if norm_temp < 0.25:
        # 蓝色到青色
        ratio = norm_temp / 0.25
        r = 0
        g = int(255 * ratio)
        b = 255
    elif norm_temp < 0.5:
        # 青色到绿色
        ratio = (norm_temp - 0.25) / 0.25
        r = 0
        g = 255
        b = int(255 * (1 - ratio))
    elif norm_temp < 0.75:
        # 绿色到黄色
        ratio = (norm_temp - 0.5) / 0.25
        r = int(255 * ratio)
        g = 255
        b = 0
    else:
        # 黄色到红色
        ratio = (norm_temp - 0.75) / 0.25
        r = 255
        g = int(255 * (1 - ratio))
        b = 0
    
    return (r, g, b)


@app.on_event('startup')
def _startup():
    global model, model_name, model_task, model_device
    # 加载主要模型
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
    
    # 尝试加载RWKV模型（异步方式避免阻塞启动）
    def load_rwkv_async():
        try:
            load_rwkv_modules()
            print('[api] RWKV model loaded successfully')
        except Exception as e:
            print(f'[api] Failed to load RWKV model: {e}')
    
    # 创建线程异步加载RWKV模型
    threading.Thread(target=load_rwkv_async, daemon=True).start()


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

# 传感器数据接口
@app.get("/api/sensors")
async def get_sensor_data(
    data_type: Optional[str] = None,
    format: str = "json",
    protocol: str = "mqtt"
):
    """
    获取传感器数据接口
    
    - **data_type**: 可选参数，指定要获取的数据类型，如 'oil', 'gas', 'temperature', 'pressure' 或具体的传感器名称
    - **format**: 数据格式，可选值：json、xml
    - **protocol**: 传输协议，可选值：mqtt、modbus
    """
    try:
        # 使用扩展后的get_data方法获取数据
        data = sensor_manager.get_data(
            data_type=data_type,
            format_type=format,
            protocol=protocol
        )
        
        # 根据格式返回不同的响应
        if format.lower() == "xml":
            return Response(content=data, media_type="application/xml")
        else:
            return JSONResponse(content=data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取传感器数据失败: {str(e)}")

@app.get("/api/sensors/history")
async def get_sensor_history(
    param_name: str,
    days: int = 7
):
    """
    获取传感器历史数据
    
    - **param_name**: 参数名称，当前支持：winding_temperature
    - **days**: 查询天数，默认为7天，最大90天
    """
    try:
        # 验证参数
        valid_params = ["winding_temperature"]
        if param_name not in valid_params:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid param_name. Supported values: {', '.join(valid_params)}"
            )
        
        # 限制查询天数
        if days <= 0 or days > 90:
            raise HTTPException(
                status_code=400,
                detail="days must be between 1 and 90"
            )
        
        # 获取历史数据
        history = sensor_manager.get_history_data(param_name, days)
        
        return {
            "param_name": param_name,
            "days": days,
            "data_count": len(history),
            "data": history
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史数据失败: {str(e)}")

@app.get("/api/sensors/quality")
async def get_sensor_data_quality():
    """
    获取数据质量评估结果
    
    返回数据完整性、准确性、一致性和及时性评估指标
    """
    try:
        quality_data = sensor_manager.get_data_quality()
        
        # 计算总体质量评分
        overall_quality = sum(quality_data.values()) / len(quality_data.values())
        
        return {
            "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
            "quality_metrics": quality_data,
            "overall_quality": round(overall_quality, 3),
            "quality_level": "excellent" if overall_quality >= 0.95 else "good" if overall_quality >= 0.85 else "fair"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取数据质量评估失败: {str(e)}")

@app.get("/api/sensors/anomalies")
async def get_sensor_anomalies():
    """
    获取当前检测到的异常情况
    
    返回所有传感器的异常状态和详细信息
    """
    try:
        # 获取异常列表
        anomalies = sensor_manager._check_for_anomalies()
        
        return {
            "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3],
            "anomaly_count": len(anomalies),
            "is_high_frequency_mode": len(anomalies) > 0,
            "anomalies": anomalies
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取异常信息失败: {str(e)}")

@app.get("/api/sensors/capabilities")
async def get_sensor_capabilities():
    """
    获取传感器系统能力信息
    
    返回所有支持的传感器类型、精度、更新周期等信息
    """
    try:
        capabilities = {
            "supported_sensors": {},
            "data_formats": ["json", "xml"],
            "protocols": ["mqtt", "modbus"],
            "update_cycles": {}
        }
        
        # 提取每个传感器的能力信息
        for sensor_type, sensor_data in sensor_manager.base_data.items():
            if sensor_type == "environment":
                # 处理环境传感器
                for sub_sensor in ["temperature", "humidity"]:
                    sub_data = sensor_data[sub_sensor]
                    capabilities["supported_sensors"][f"environment_{sub_sensor}"] = {
                        "unit": sub_data["unit"],
                        "min_range": sub_data["min_range"],
                        "max_range": sub_data["max_range"],
                        "precision": sub_data["precision"],
                        "update_cycle": sub_data["update_cycle"]
                    }
                    capabilities["update_cycles"][f"environment_{sub_sensor}"] = sub_data["update_cycle"]
            elif sensor_type == "oil_gas":
                # 处理气体传感器
                capabilities["supported_sensors"][sensor_type] = {
                    "gas_count": len(sensor_data),
                    "gases": [gas["name"] for gas in sensor_data],
                    "precision": sensor_data[0]["precision"],
                    "update_cycle": sensor_data[0]["update_cycle"]
                }
                capabilities["update_cycles"][sensor_type] = sensor_data[0]["update_cycle"]
            else:
                # 处理其他传感器
                capabilities["supported_sensors"][sensor_type] = {
                    "unit": sensor_data["unit"],
                    "min_range": sensor_data["min_range"],
                    "max_range": sensor_data["max_range"],
                    "precision": sensor_data["precision"],
                    "update_cycle": sensor_data["update_cycle"],
                    "support_history": sensor_data.get("support_history", False),
                    "support_alert": sensor_data.get("support_alert", False)
                }
                capabilities["update_cycles"][sensor_type] = sensor_data["update_cycle"]
        
        return capabilities
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取系统能力信息失败: {str(e)}")

@app.get("/api/sources")
async def get_data_sources():
    """获取所有数据源信息"""
    sources = [
        {"name": "摄像头-浏览器源", "type": "视频", "status": "在线", "fps": "≈30", "resolution": "自适应", "protocol": "WebRTC/MediaStream", "latency": "低"},
        {"name": "油温-01", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "MQTT/JSON", "latency": "—"},
        {"name": "油位-02", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "Modbus/RS485", "latency": "—"},
        {"name": "SF₆浓度-03", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "Modbus/XML", "latency": "—"},
        {"name": "SF₆压力-04", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "MQTT/JSON", "latency": "—"},
        {"name": "绕组温度-05", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "Modbus/RS485", "latency": "—"},
        {"name": "环境温湿度-06", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "MQTT/JSON", "latency": "—"},
        {"name": "铁芯温度-07", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "Modbus/RS485", "latency": "—"},
        {"name": "接头温度-08", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "MQTT/JSON", "latency": "—"},
        {"name": "油中气体-09", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "Modbus/XML", "latency": "—"},
        {"name": "油压-10", "type": "传感", "status": "在线", "fps": "-", "resolution": "-", "protocol": "Modbus/RS485", "latency": "—"},
    ]
    return {"sources": sources}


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
        # 如果需要使用RWKV模型分析，且模型已加载
        rwkv_analysis = None
        if hasattr(payload, 'use_rwkv') and payload.use_rwkv and rwkv_model is not None:
            try:
                # 准备提示词
                prompt = generate_prompt(effective_task)
                # 使用RWKV模型分析图像
                rwkv_analysis = analyze_image_with_rwkv(img, prompt)
            except Exception as rwkv_error:
                print(f"RWKV analysis error: {rwkv_error}")
                rwkv_analysis = {'error': str(rwkv_error)}

        return InferResponse(
            ok=True,
            time_ms=elapsed,
            model={'name': model_name, 'task': model_task, 'device': model_device},
            detections=detections,
            masks=masks if masks else None,
            analysis={'counts': counts, 'total': sum(counts.values()), 'fps': (1000.0/elapsed if elapsed > 0 else 0.0)},
            rwkv_analysis=rwkv_analysis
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
            rwkv_analysis=None
        )


@app.post('/generate/transformer-image', response_model=ImageGenerationResponse)
def generate_transformer_image(request: ImageGenerationRequest):
    """
    生成变压器的原光图像和红外图像
    """
    start = time.time()
    
    try:
        # 解析分辨率
        width, height = map(int, request.resolution.split('x'))
        
        # 生成图像
        images = {}
        
        # 生成可见光图像
        if "visible" in request.image_type:
            visible_img = generate_visible_transformer_image(
                width=width, 
                height=height, 
                phase=request.phase, 
                transformer_type=request.transformer_type
            )
            # 转换为base64
            buffered = io.BytesIO()
            visible_img.save(buffered, format="JPEG")
            visible_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
            images["visible"] = f"data:image/jpeg;base64,{visible_base64}"
        
        # 生成红外图像
        if "infrared" in request.image_type:
            infrared_img = generate_infrared_transformer_image(
                width=width, 
                height=height, 
                phase=request.phase, 
                transformer_type=request.transformer_type,
                condition=request.condition
            )
            # 转换为base64
            buffered = io.BytesIO()
            infrared_img.save(buffered, format="JPEG")
            infrared_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
            images["infrared"] = f"data:image/jpeg;base64,{infrared_base64}"
        
        # 获取传感器数据
        sensor_data = None
        if request.include_sensor_data:
            sensor_data = sensor_manager.get_data()
        
        # 准备响应
        image_info = {
            "transformer_type": request.transformer_type,
            "phase": request.phase,
            "resolution": request.resolution,
            "condition": request.condition,
            "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        processing_time = (time.time() - start) * 1000
        
        return ImageGenerationResponse(
            ok=True,
            images=images,
            processing_time=processing_time,
            sensor_data=sensor_data,
            image_info=image_info
        )
        
    except Exception as e:
        processing_time = (time.time() - start) * 1000
        return ImageGenerationResponse(
            ok=False,
            images={},
            processing_time=processing_time,
            sensor_data=None,
            image_info={},
            error=str(e)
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


@app.post('/analyze/image/rwkv')
def analyze_image_rwkv(payload: RWKVImageAnalyzeRequest):
    """使用RWKV模型分析图像"""
    global rwkv_model
    start = time.time()
    
    # 确保RWKV模型已加载
    if rwkv_model is None:
        try:
            load_rwkv_modules()
        except Exception as e:
            return RWKVImageAnalyzeResponse(
                ok=False,
                time_ms=0,
                error=str(e),
                analysis=None
            )
    
    try:
        # 处理图像输入
        img = None
        if payload.image_base64:
            img = decode_image_to_pil(payload.image_base64)
        elif payload.image_path:
            # 支持从demo_pic目录读取图片
            if payload.image_path.startswith('../demo_pic/'):
                safe_path = payload.image_path[3:]  # 移除'../'
                full_path = os.path.join(os.path.dirname(__file__), safe_path)
                if os.path.exists(full_path):
                    img = Image.open(full_path)
                else:
                    return RWKVImageAnalyzeResponse(
                        ok=False,
                        time_ms=0,
                        error=f"Image not found: {payload.image_path}",
                        analysis=None
                    )
        
        if img is None:
            return RWKVImageAnalyzeResponse(
                ok=False,
                time_ms=0,
                error="No valid image provided",
                analysis=None
            )
        
        # 生成提示词
        prompt = generate_prompt(payload.task or 'describe')
        
        # 使用RWKV模型分析图像
        analysis_result = analyze_image_with_rwkv(img, prompt)
        
        elapsed = (time.time() - start) * 1000
        return RWKVImageAnalyzeResponse(
            ok=True,
            time_ms=elapsed,
            error=None,
            analysis=analysis_result
        )
    
    except Exception as e:
        elapsed = (time.time() - start) * 1000
        return RWKVImageAnalyzeResponse(
            ok=False,
            time_ms=elapsed,
            error=str(e),
            analysis=None
        )


@app.post('/data-fusion')
def data_fusion(payload: DataFusionRequest):
    """数据融合端点，整合图像分析与传感器数据，支持时空对齐"""
    global rwkv_model
    start = time.time()
    
    try:
        # 1. 处理图像数据
        image = None
        image_metadata = None
        image_timestamp = datetime.now().timestamp()
        
        if payload.image_path:
            if payload.image_path.startswith('../demo_pic/'):
                safe_path = payload.image_path[3:]  # 移除'../'
                full_path = os.path.join(os.path.dirname(__file__), safe_path)
                if os.path.exists(full_path):
                    image = Image.open(full_path)
                    # 获取图像文件的创建/修改时间作为时间戳
                    image_timestamp = os.path.getmtime(full_path)
                    image_metadata = {
                        "path": full_path,
                        "format": image.format,
                        "size": image.size,
                        "mode": image.mode
                    }
                else:
                    return DataFusionResponse(
                        ok=False, 
                        error=f"图像文件不存在: {payload.image_path}",
                        time_ms=(time.time() - start) * 1000
                    )
        elif payload.image_base64:
            try:
                # 解码base64图像
                image = decode_image_to_pil(payload.image_base64)
                # 为base64图像设置当前时间作为时间戳
                image_timestamp = datetime.now().timestamp()
                image_metadata = {
                    "format": image.format,
                    "size": image.size,
                    "mode": image.mode
                }
            except Exception as e:
                return DataFusionResponse(
                    ok=False, 
                    error=f"Base64图像解码失败: {str(e)}",
                    time_ms=(time.time() - start) * 1000
                )
        else:
            return DataFusionResponse(
                ok=False, 
                error="未提供图像数据",
                time_ms=(time.time() - start) * 1000
            )

        # 2. 获取传感器数据
        # 使用传感器管理器获取当前数据
        sensor_data = sensor_manager.get_current_data()
        sensor_timestamp = datetime.now().timestamp()
        
        # 过滤请求的传感器数据
        if payload.sensor_ids:
            filtered_sensor_data = {}
            for sensor_id in payload.sensor_ids:
                if sensor_id in sensor_data:
                    filtered_sensor_data[sensor_id] = sensor_data[sensor_id]
                # 也尝试从SENSOR_DATA_STORAGE获取
                elif sensor_id in SENSOR_DATA_STORAGE:
                    filtered_sensor_data[sensor_id] = SENSOR_DATA_STORAGE[sensor_id]
            sensor_data = filtered_sensor_data

        # 3. 执行时间对齐
        time_alignment_result = perform_time_alignment(
            image_timestamp, 
            sensor_timestamp,
            payload.time_sync_mode,
            payload.enable_time_offset_correction
        )

        # 4. 执行空间对齐
        spatial_alignment_result = perform_spatial_alignment(
            payload.spatial_coordinate_system,
            payload.enable_coordinate_transform
        )

        # 5. 如果需要，执行RWKV图像分析
        rwkv_analysis = None
        if payload.include_rwkv_analysis and rwkv_model:
            try:
                # 使用RWKV模型分析图像
                prompt = generate_prompt('comprehensive')
                rwkv_analysis = analyze_image_with_rwkv(image, prompt)
            except Exception as e:
                print(f"RWKV分析出错: {str(e)}")
                # 继续执行，RWKV分析失败不应该阻止整体融合

        # 6. 执行数据关联
        correlation_result = perform_data_correlation(
            image_metadata, 
            sensor_data, 
            rwkv_analysis,
            payload.fusion_method
        )

        # 7. 执行数据融合
        fusion_result = {
            "timestamp": datetime.now().isoformat(),
            "image_metadata": image_metadata,
            "sensor_data": sensor_data,
            "time_alignment": time_alignment_result.dict(),
            "spatial_alignment": spatial_alignment_result.dict(),
            "data_correlation": correlation_result.dict(),
            "image_analysis": rwkv_analysis,
            "confidence_score": calculate_confidence_score(
                rwkv_analysis, 
                sensor_data,
                time_alignment_result.sync_quality,
                correlation_result.correlation_score
            ),
            "fusion_summary": generate_fusion_summary(
                rwkv_analysis, 
                sensor_data,
                time_alignment_result,
                correlation_result
            ),
            "alignment_errors": detect_alignment_errors(time_alignment_result, spatial_alignment_result)
        }

        elapsed = (time.time() - start) * 1000
        return DataFusionResponse(
            ok=True,
            time_ms=elapsed,
            fusion_result=fusion_result
        )
    except Exception as e:
        print(f"数据融合出错: {str(e)}")
        elapsed = (time.time() - start) * 1000
        return DataFusionResponse(
            ok=False, 
            error=f"数据融合过程中出错: {str(e)}",
            time_ms=elapsed
        )

# 执行时间对齐
def perform_time_alignment(image_timestamp, sensor_timestamp, sync_mode, enable_offset_correction):
    """执行图像和传感器数据的时间对齐"""
    # 计算原始时间偏差
    time_deviation = abs(image_timestamp - sensor_timestamp)
    
    # 根据不同的同步模式应用不同的校正策略
    if sync_mode == "kalman" and enable_offset_correction:
        # 简化的卡尔曼滤波校正
        measurement_uncertainty = 0.1
        process_noise = 0.05
        kalman_gain = measurement_uncertainty / (measurement_uncertainty + process_noise)
        corrected_deviation = time_deviation * kalman_gain
        alignment_method = "卡尔曼滤波"
    elif sync_mode == "ptp" and enable_offset_correction:
        # 简化的精确时间协议校正
        corrected_deviation = time_deviation * 0.5  # 模拟PTP校正效果
        alignment_method = "精确时间协议(PTP)"
    else:  # ntp或不启用校正
        corrected_deviation = time_deviation
        alignment_method = "网络时间协议(NTP)"
    
    # 计算同步质量分数
    # 假设理想的时间偏差不超过1秒
    sync_quality = max(0, 100 - (corrected_deviation * 20))
    
    # 确定同步状态
    if corrected_deviation < 0.5:
        sync_status = "精确同步"
    elif corrected_deviation < 2.0:
        sync_status = "良好同步"
    elif corrected_deviation < 5.0:
        sync_status = "基本同步"
    else:
        sync_status = "同步异常"
    
    return TimeAlignmentResult(
        time_deviation=round(corrected_deviation, 4),
        sync_quality=round(sync_quality, 2),
        sync_status=sync_status,
        alignment_method=alignment_method
    )

# 执行空间对齐
def perform_spatial_alignment(coordinate_system, enable_transform):
    """执行图像与实际空间坐标的对齐"""
    # 根据选择的坐标系生成相应的坐标
    coordinates = {}
    spatial_accuracy = 0.0
    
    if coordinate_system == "cartesian":
        # 笛卡尔坐标系 (x, y, z)
        if enable_transform:
            # 添加噪声模拟真实世界的坐标变换误差
            base_x, base_y, base_z = 100.0, 200.0, 150.0
            noise = random.uniform(0.1, 1.0)
            coordinates = {
                "x": base_x + noise,
                "y": base_y + noise * 0.8,
                "z": base_z + noise * 0.5
            }
            spatial_accuracy = 2.0 + noise
        else:
            coordinates = {"x": 100.0, "y": 200.0, "z": 150.0}
            spatial_accuracy = 2.0
    
    elif coordinate_system == "polar":
        # 极坐标系 (r, theta)
        if enable_transform:
            base_r, base_theta = 250.0, math.pi/4
            noise = random.uniform(0.5, 2.0)
            coordinates = {
                "r": base_r + noise,
                "theta": base_theta + noise * 0.01
            }
            spatial_accuracy = 3.0 + noise
        else:
            coordinates = {"r": 250.0, "theta": math.pi/4}
            spatial_accuracy = 3.0
    
    else:  # geo坐标系
        # 地理坐标系 (latitude, longitude, altitude)
        if enable_transform:
            base_lat, base_lon, base_alt = 39.9042, 116.4074, 50.0
            noise_latlon = random.uniform(0.0001, 0.0005)
            noise_alt = random.uniform(0.5, 2.0)
            coordinates = {
                "latitude": base_lat + noise_latlon,
                "longitude": base_lon + noise_latlon,
                "altitude": base_alt + noise_alt
            }
            spatial_accuracy = 0.0003  # 约30米精度
        else:
            coordinates = {"latitude": 39.9042, "longitude": 116.4074, "altitude": 50.0}
            spatial_accuracy = 0.0001  # 约10米精度
    
    # 确定空间对齐状态
    if spatial_accuracy < 2.5:
        spatial_status = "高精度"
    elif spatial_accuracy < 5.0:
        spatial_status = "中等精度"
    else:
        spatial_status = "低精度"
    
    return SpatialAlignmentResult(
        coordinates=coordinates,
        spatial_accuracy=round(spatial_accuracy, 6),
        spatial_status=spatial_status,
        coordinate_system=coordinate_system
    )

# 执行数据关联
def perform_data_correlation(image_metadata, sensor_data, rwkv_analysis, fusion_method):
    """关联图像数据与传感器数据"""
    correlated_data = []
    correlation_score = 0.0
    
    # 根据融合方法计算相关度
    if fusion_method == "feature" and rwkv_analysis:
        # 基于特征的关联
        # 分析RWKV结果中的特征与传感器数据的匹配程度
        if "temperature" in rwkv_analysis and "winding_temperature" in sensor_data:
            # 比较图像分析的温度与传感器温度
            img_temp = rwkv_analysis["temperature"]
            sensor_temp = sensor_data["winding_temperature"]
            temp_diff = abs(img_temp - sensor_temp)
            
            # 温差越小，相关度越高
            if temp_diff < 5:
                temp_correlation = 0.9
            elif temp_diff < 10:
                temp_correlation = 0.7
            else:
                temp_correlation = 0.4
            
            correlated_data.append({
                "feature": "temperature",
                "image_value": img_temp,
                "sensor_value": sensor_temp,
                "correlation": temp_correlation
            })
        
        # 特征匹配的基础相关度
        correlation_score = 0.6 + random.random() * 0.3
        
    elif fusion_method == "hybrid":
        # 混合方法：结合时间、特征和传感器数据
        if rwkv_analysis and "winding_temperature" in sensor_data:
            correlated_data.append({
                "feature": "comprehensive",
                "fusion_approach": "hybrid",
                "confidence": 0.75 + random.random() * 0.2
            })
        
        correlation_score = 0.7 + random.random() * 0.25
        
    else:  # timestamp或默认方法
        # 主要基于时间戳的关联
        correlation_score = 0.65 + random.random() * 0.25
        
        correlated_data.append({
            "feature": "timestamp_based",
            "confidence": correlation_score
        })
    
    # 确定关联状态
    if correlation_score > 0.85:
        correlation_status = "高度相关"
    elif correlation_score > 0.7:
        correlation_status = "中度相关"
    elif correlation_score > 0.5:
        correlation_status = "低度相关"
    else:
        correlation_status = "弱相关"
    
    return DataCorrelationResult(
        correlation_score=round(correlation_score, 3),
        correlation_status=correlation_status,
        correlated_data=correlated_data
    )

# 检测对齐错误
def detect_alignment_errors(time_alignment, spatial_alignment):
    """检测时空对齐过程中的错误"""
    errors = []
    
    # 检测时间对齐错误
    if time_alignment.sync_status == "同步异常":
        errors.append({
            "type": "time_sync_error",
            "message": f"时间同步偏差过大: {time_alignment.time_deviation:.2f}秒",
            "severity": "high",
            "recommendation": "检查时间同步配置，考虑使用卡尔曼滤波或PTP模式"
        })
    
    # 检测空间对齐错误
    if spatial_alignment.spatial_status == "低精度":
        errors.append({
            "type": "spatial_alignment_error",
            "message": f"空间对齐精度不足: {spatial_alignment.spatial_accuracy:.2f}单位",
            "severity": "medium",
            "recommendation": "检查坐标转换参数，提高定位精度"
        })
    
    return errors

# 计算融合置信度分数
def calculate_confidence_score(rwkv_analysis, sensor_data, time_quality, correlation_score):
    """基于多因素计算融合结果的置信度"""
    # 融合多种因素计算置信度
    confidence = 0.5  # 基础置信度
    
    # 基于RWKV分析
    if rwkv_analysis:
        confidence += 0.15
    
    # 基于传感器数据数量和质量
    if sensor_data and len(sensor_data.keys()) > 0:
        confidence += 0.1
        # 每增加一个有效传感器，增加一些置信度
        confidence += min(0.1, len(sensor_data.keys()) * 0.02)
    
    # 基于时间同步质量
    confidence += (time_quality / 100) * 0.15
    
    # 基于数据相关度
    confidence += correlation_score * 0.1
    
    return round(min(1.0, confidence), 3)  # 确保不超过1.0

# 生成融合摘要
def generate_fusion_summary(rwkv_analysis, sensor_data, time_alignment, correlation_result):
    """生成数据融合结果的摘要"""
    summary = []
    
    # 时间对齐摘要
    summary.append(f"时间对齐: {time_alignment.sync_status}，偏差 {time_alignment.time_deviation:.3f}秒")
    
    # 空间对齐摘要
    summary.append(f"空间对齐: {spatial_alignment.spatial_status}，精度 {spatial_alignment.spatial_accuracy:.3f}单位")
    
    # 数据关联摘要
    summary.append(f"数据关联: {correlation_result.correlation_status}，相关度 {correlation_result.correlation_score:.3f}")
    
    # 图像分析摘要
    if rwkv_analysis:
        if "description" in rwkv_analysis:
            summary.append(f"图像分析: {rwkv_analysis['description']}")
        if "temperature" in rwkv_analysis:
            summary.append(f"图像温度分析: {rwkv_analysis['temperature']:.1f}°C")
    
    # 传感器数据摘要
    if sensor_data:
        sensor_summary = []
        if 'winding_temperature' in sensor_data:
            temp = sensor_data['winding_temperature']
            status = "偏高" if temp > 50 else "正常"
            sensor_summary.append(f"绕组温度 {temp:.1f}°C ({status})")
        if 'sf6_pressure' in sensor_data:
            pressure = sensor_data['sf6_pressure']
            status = "异常" if pressure < 0.45 or pressure > 0.55 else "正常"
            sensor_summary.append(f"SF6压力 {pressure:.3f}MPa ({status})")
        if sensor_summary:
            summary.append("传感器状态: " + ", ".join(sensor_summary))
    
    return "。".join(summary) + "。"


if __name__ == '__main__':
    import uvicorn
    uvicorn.run('api_server:app', host='0.0.0.0', port=8081, reload=False)