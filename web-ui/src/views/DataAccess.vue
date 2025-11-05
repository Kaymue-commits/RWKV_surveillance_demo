<template>
  <div class="page">
    <el-row :gutter="12">
      <!-- 摄像头列表 / 本地视频选择 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>数据源</span>
              <el-button size="small" type="primary" text :loading="loadingDevices" @click="loadDevices" v-if="sourceType==='camera'">刷新</el-button>
            </div>
          </template>

          <el-form label-width="100px" size="small" style="margin-bottom:8px">
            <el-form-item label="源类型">
              <el-radio-group v-model="sourceType" @change="onSourceTypeChange">
                <el-radio-button label="camera">摄像头</el-radio-button>
                <el-radio-button label="file">本地视频</el-radio-button>
              </el-radio-group>
            </el-form-item>
            <el-form-item v-if="sourceType==='file'" label="选择视频">
              <input type="file" accept="video/*" @change="onPickFile" />
            </el-form-item>
          </el-form>

          <template v-if="sourceType==='camera'">
            <el-empty v-if="cameras.length === 0" description="未检测到摄像头设备" />
            <el-table v-else :data="cameras" height="280" highlight-current-row size="small" @row-click="onSelectCamera">
              <el-table-column prop="label" label="名称" />
              <el-table-column prop="deviceId" label="标识符" />
            </el-table>
            <div class="list-footer">
              <el-alert type="info" show-icon title="若无名称，请先授权摄像头以显示设备标签" />
            </div>
          </template>

          <el-card style="margin-top:12px" shadow="hover">
            <template #header>视频接入参数</template>
            <el-form label-width="120px" :disabled="isSwitching || sourceType==='file'">
              <el-form-item label="目标分辨率">
                <el-select v-model="preferredResolution" style="width: 220px">
                  <el-option label="1920x1080" value="1920x1080" />
                  <el-option label="1280x720" value="1280x720" />
                  <el-option label="640x480" value="640x480" />
                </el-select>
              </el-form-item>
              <el-form-item label="目标帧率">
                <el-slider v-model="preferredFps" :min="15" :max="60" :step="1" show-input />
              </el-form-item>
              <el-form-item label="低延迟要求">
                <el-tag type="success">尽量≤500ms</el-tag>
              </el-form-item>
            </el-form>
          </el-card>

          <el-card style="margin-top:16px; border: 2px solid #444; border-radius: 8px;" shadow="always">
            <template #header>
              <div style="font-size: 16px; font-weight: bold; color: #ffffff;">AI推理服务</div>
            </template>
            <div class="ai-service-info">
              <div class="ai-service-item">
                <div class="ai-label">服务状态</div>
                <div class="ai-value">
                  <el-tag :type="backendOk ? 'success' : 'danger'" effect="dark" style="font-size: 14px; padding: 8px 12px;">{{ backendOk ? '在线' : '离线' }}</el-tag>
                  <span style="margin-left:8px; font-size: 14px; color: #ffffff;">{{ backendMsg }}</span>
                </div>
              </div>
              <div class="ai-service-item">
                <div class="ai-label">推理</div>
                <div class="ai-value" style="font-size: 16px; font-weight: bold; color: #ffffff;">{{ aiEnabled ? '已启用' : '未启用' }}</div>
              </div>
              <div class="ai-service-item">
                <div class="ai-label">延迟</div>
                <div class="ai-value" style="font-size: 16px; font-weight: bold; color: #ffffff;">{{ inferLatency.toFixed(0) }} ms</div>
              </div>
              <div class="ai-service-item">
                <div class="ai-label">推理FPS</div>
                <div class="ai-value" style="font-size: 16px; font-weight: bold; color: #ffffff;">{{ inferFps.toFixed(1) }}</div>
              </div>
            </div>
          </el-card>
        </el-card>
      </el-col>

      <!-- 实时视频与分析 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>实时视频预览</span>
              <div>
                <el-tag v-if="sourceType==='camera' && currentCameraLabel" type="info">当前摄像头：{{ currentCameraLabel }}</el-tag>
                <el-tag v-if="isSwitching" type="warning" style="margin-left:8px">切换中…</el-tag>
                <el-switch style="margin-left:12px" v-model="aiEnabled" active-text="启用智能识别" inactive-text="关闭智能识别" />
              </div>
            </div>
          </template>
          <div class="video-wrap">
            <video ref="videoRef" class="video" autoplay playsinline muted @loadedmetadata="updateVideoMetrics"></video>
            <canvas ref="canvasRef" class="overlay"></canvas>
          </div>
          <div class="controls">
            <el-button v-if="!isAnalyzing" type="primary" :disabled="!canAnalyze" @click="startAnalysis">开始分析</el-button>
            <el-button v-else type="warning" :disabled="!isAnalyzing" @click="stopAnalysis">停止分析</el-button>
            <el-button type="default" :disabled="!canRestart" @click="restartStream">重新打开流</el-button>
          </div>
          <el-card shadow="always" style="margin-top:16px; border: 2px solid #444; border-radius: 8px;">
            <el-row :gutter="16">
              <el-col :span="6">
                <div class="metric-item">
                  <div class="metric-label">亮度</div>
                  <div class="metric-value">{{ metrics.brightness.toFixed(2) }}</div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="metric-item">
                  <div class="metric-label">运动</div>
                  <div class="metric-value">{{ metrics.motion.toFixed(2) }}</div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="metric-item">
                  <div class="metric-label">帧率(估计)</div>
                  <div class="metric-value">{{ metrics.fps.toFixed(1) }}</div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="metric-item">
                  <div class="metric-label">分辨率</div>
                  <div class="metric-value">{{ metrics.width }}x{{ metrics.height }}</div>
                </div>
              </el-col>
            </el-row>
          </el-card>
          
          <el-card shadow="always" style="margin-top:16px; border: 2px solid #444; border-radius: 8px;">
            <el-row :gutter="16">
              <el-col :span="8">
                <div class="metric-item">
                  <div class="metric-label">检测总数</div>
                  <div class="metric-value">{{ analysis.total }}</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="metric-item">
                  <div class="metric-label">Top类别</div>
                  <div class="metric-value">{{ topClassText }}</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="metric-item">
                  <div class="metric-label">服务URL</div>
                  <div class="metric-value">{{ backendUrl }}</div>
                </div>
              </el-col>
            </el-row>
          </el-card>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top:12px" shadow="hover">
      <template #header>接入源状态</template>
      <el-table :data="sources" border size="small">
        <el-table-column prop="name" label="名称" width="160" />
        <el-table-column prop="sourceType" label="类型" width="120" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column prop="fps" label="帧率" width="100" />
        <el-table-column prop="resolution" label="分辨率" />
        <el-table-column prop="protocol" label="协议/格式" />
        <el-table-column prop="latency" label="延迟" width="100" />
      </el-table>
    </el-card>

    <!-- 实时传感器数据监测 -->
    <el-card style="margin-top:12px" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>实时传感器数据监测</span>
          <el-button size="small" type="primary" @click="refreshSensorData">刷新数据</el-button>
        </div>
      </template>
      
      <el-tabs v-model="activeSensorTab" type="border-card" style="margin-bottom: 16px;">
        <!-- 油类数据 -->
        <el-tab-pane label="油类数据">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">油中溶解气体</div></template>
                <el-table :data="oilGasData" size="small" border>
                  <el-table-column prop="name" label="组分" width="80" />
                  <el-table-column prop="value" label="浓度(μL/L)" width="100" />
                  <el-table-column prop="unit" label="单位" width="60" />
                  <el-table-column prop="status" label="状态" width="80">
                    <template #default="scope">
                      <el-tag :type="scope.row.status === '正常' ? 'success' : 'warning'" effect="dark">
                        {{ scope.row.status }}
                      </el-tag>
                    </template>
                  </el-table-column>
                </el-table>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤1小时</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">油位监测</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value">{{ oilLevel.value }}%</div>
                  <div class="sensor-label">当前油位</div>
                  <div class="sensor-range">测量范围: 0~100%</div>
                  <div class="sensor-precision">精度: ±1% FS</div>
                  <div class="sensor-status" :class="oilLevel.status">
                    {{ oilLevel.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="signal-type">信号: 4~20mA / RS485</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">油温监测</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value">{{ oilTemperature.value }}℃</div>
                  <div class="sensor-label">当前油温</div>
                  <div class="sensor-range">测量范围: -20℃~100℃</div>
                  <div class="sensor-precision">精度: ±0.5℃</div>
                  <div class="sensor-status" :class="oilTemperature.status">
                    {{ oilTemperature.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤1分钟</span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 气类数据 -->
        <el-tab-pane label="气类数据">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">SF₆气体浓度</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value">{{ sf6Concentration.value }}ppm</div>
                  <div class="sensor-label">当前浓度</div>
                  <div class="sensor-range">测量范围: 0~1000ppm</div>
                  <div class="sensor-precision">精度: ±5ppm</div>
                  <div class="sensor-status" :class="sf6Concentration.status">
                    {{ sf6Concentration.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤10分钟</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="16">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">环境温湿度</div></template>
                <el-row :gutter="16">
                  <el-col :span="12">
                    <div class="sensor-metric">
                      <div class="sensor-value">{{ environment.temperature.value }}℃</div>
                      <div class="sensor-label">环境温度</div>
                      <div class="sensor-range">测量范围: -40℃~70℃</div>
                      <div class="sensor-precision">精度: ±0.3℃</div>
                      <div class="sensor-status" :class="environment.temperature.status">
                        {{ environment.temperature.status === 'normal' ? '正常' : '异常' }}
                      </div>
                    </div>
                  </el-col>
                  <el-col :span="12">
                    <div class="sensor-metric">
                      <div class="sensor-value">{{ environment.humidity.value }}% RH</div>
                      <div class="sensor-label">环境湿度</div>
                      <div class="sensor-range">测量范围: 0~100% RH</div>
                      <div class="sensor-precision">精度: ±3% RH</div>
                      <div class="sensor-status" :class="environment.humidity.status">
                        {{ environment.humidity.status === 'normal' ? '正常' : '异常' }}
                      </div>
                    </div>
                  </el-col>
                </el-row>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤5分钟</span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 温度数据 -->
        <el-tab-pane label="温度数据">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">绕组温度</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value">{{ windingTemperature.value }}℃</div>
                  <div class="sensor-label">当前温度</div>
                  <div class="sensor-range">测量范围: 0~150℃</div>
                  <div class="sensor-precision">精度: ±1℃</div>
                  <div class="sensor-status" :class="windingTemperature.status">
                    {{ windingTemperature.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="feature">支持历史曲线存储</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">铁芯温度</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value">{{ coreTemperature.value }}℃</div>
                  <div class="sensor-label">当前温度</div>
                  <div class="sensor-range">测量范围: 0~120℃</div>
                  <div class="sensor-precision">精度: ±1℃</div>
                  <div class="sensor-status" :class="coreTemperature.status">
                    {{ coreTemperature.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤1分钟</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">接头温度</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value">{{ jointTemperature.value }}℃</div>
                  <div class="sensor-label">当前温度</div>
                  <div class="sensor-range">测量范围: -20℃~150℃</div>
                  <div class="sensor-precision">精度: ±2℃</div>
                  <div class="sensor-status" :class="jointTemperature.status">
                    {{ jointTemperature.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="feature">支持超温预警配置</span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 压力数据 -->
        <el-tab-pane label="压力数据">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">SF₆气室压力</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value">{{ sf6Pressure.value }}MPa</div>
                  <div class="sensor-label">当前压力</div>
                  <div class="sensor-range">测量范围: 0.1~0.8MPa</div>
                  <div class="sensor-precision">精度: ±0.01MPa</div>
                  <div class="sensor-status" :class="sf6Pressure.status">
                    {{ sf6Pressure.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤10分钟</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">油压监测</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value">{{ oilPressure.value }}MPa</div>
                  <div class="sensor-label">当前压力</div>
                  <div class="sensor-range">测量范围: 0~1.6MPa</div>
                  <div class="sensor-precision">精度: ±0.02MPa</div>
                  <div class="sensor-status" :class="oilPressure.status">
                    {{ oilPressure.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤1分钟</span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onBeforeUnmount, nextTick, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

interface CameraItem { label: string; deviceId: string }

const sourceType = ref<'camera'|'file'>('camera')
const fileUrl = ref<string | null>(null)

const backendUrl = 'http://localhost:8081'
const backendOk = ref(false)
const backendMsg = ref('未连接')
const aiEnabled = ref(false)
const inferBusy = ref(false)
const inferLatency = ref(0)
const inferFps = ref(0)
let lastInferTick = performance.now()

const analysis = reactive({ total: 0, counts: {} as Record<string, number> })
const detections = ref<any[]>([])
const masks = ref<any[]|null>(null)

const cameras = ref<CameraItem[]>([])
const loadingDevices = ref(false)
const currentDeviceId = ref<string | null>(null)
const currentCameraLabel = ref<string>('')
const isSwitching = ref(false)

const preferredResolution = ref<'1920x1080' | '1280x720' | '640x480'>('1280x720')
const preferredFps = ref(30)

const videoRef = ref<HTMLVideoElement | null>(null)
const canvasRef = ref<HTMLCanvasElement | null>(null)
let mediaStream: MediaStream | null = null

const isAnalyzing = ref(false)
let rafId: number | null = null
let lastFrame: ImageData | null = null
let lastTick = performance.now()
let frames = 0

const metrics = reactive({ brightness: 0, motion: 0, fps: 0, width: 0, height: 0 })

// 传感器数据源定义
const sources = ref([
  { name: '摄像头-浏览器源', sourceType: '视频', status: '在线', fps: '≈30', resolution: '自适应', protocol: 'WebRTC/MediaStream', latency: '低' },
  { name: '油温-01', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'MQTT/JSON', latency: '—' },
  { name: '油位-02', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'Modbus/RS485', latency: '—' },
  { name: 'SF₆浓度-03', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'Modbus/XML', latency: '—' },
  { name: 'SF₆压力-04', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'MQTT/JSON', latency: '—' },
  { name: '绕组温度-05', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'Modbus/RS485', latency: '—' },
  { name: '环境温湿度-06', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'MQTT/JSON', latency: '—' },
  { name: '铁芯温度-07', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'Modbus/RS485', latency: '—' },
  { name: '接头温度-08', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'MQTT/JSON', latency: '—' },
  { name: '油中气体-09', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'Modbus/XML', latency: '—' },
  { name: '油压-10', sourceType: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'Modbus/RS485', latency: '—' },
])

const canAnalyze = computed(() => {
  if (sourceType.value === 'camera') return !!currentDeviceId.value && !isSwitching.value
  if (sourceType.value === 'file') return !!fileUrl.value
  return false
})
const canRestart = computed(() => sourceType.value === 'camera' && !!currentDeviceId.value && !isSwitching.value)

const topClassText = computed(() => {
  const entries = Object.entries(analysis.counts || {})
  if (!entries.length) return '-'
  const sorted = entries.sort((a, b) => b[1] - a[1])
  return `${sorted[0][0]}(${sorted[0][1]})`
})

// 传感器数据相关状态
const activeSensorTab = ref('0')
const sensorUpdateTime = ref('')

// 油类数据
const oilGasData = reactive([
  { name: 'H₂', value: 22.5, unit: 'μL/L', status: '正常' },
  { name: 'CH₄', value: 15.8, unit: 'μL/L', status: '正常' },
  { name: 'C₂H₂', value: 0.3, unit: 'μL/L', status: '正常' },
  { name: 'C₂H₄', value: 8.2, unit: 'μL/L', status: '正常' },
  { name: 'C₂H₆', value: 5.6, unit: 'μL/L', status: '正常' },
  { name: 'CO', value: 45.2, unit: 'μL/L', status: '正常' },
  { name: 'CO₂', value: 120.8, unit: 'μL/L', status: '正常' },
  { name: 'O₂', value: 35.4, unit: 'μL/L', status: '正常' },
  { name: 'N₂', value: 52.1, unit: 'μL/L', status: '正常' },
  { name: 'H₂O', value: 8.7, unit: 'μL/L', status: '正常' },
])

const oilLevel = reactive({ value: 68.5, status: 'normal' })
const oilTemperature = reactive({ value: 42.3, status: 'normal' })

// 气类数据
const sf6Concentration = reactive({ value: 35, status: 'normal' })
const environment = reactive({
  temperature: { value: 25.8, status: 'normal' },
  humidity: { value: 62.3, status: 'normal' }
})

// 温度数据
const windingTemperature = reactive({ value: 58.6, status: 'normal' })
const coreTemperature = reactive({ value: 52.1, status: 'normal' })
const jointTemperature = reactive({ value: 48.3, status: 'normal' })

// 压力数据
const sf6Pressure = reactive({ value: 0.45, status: 'normal' })
const oilPressure = reactive({ value: 0.82, status: 'normal' })

// 从API获取传感器数据
async function fetchSensorData(dataType = null) {
  try {
    const url = dataType ? `/api/sensors?data_type=${dataType}` : '/api/sensors'
    const response = await axios.get(url, {
      baseURL: 'http://localhost:8081'
    })
    
    const data = response.data
    
    // 更新时间戳
    sensorUpdateTime.value = data.timestamp ? data.timestamp : new Date().toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false
    })
    
    // 更新油中溶解气体数据
    if (data.data?.oil_gas) {
      data.data.oil_gas.forEach((gas, index) => {
        if (oilGasData[index]) {
          oilGasData[index].value = gas.value
          oilGasData[index].status = gas.status
        }
      })
    }
    
    // 更新油位数据
    if (data.data?.oil_level) {
      oilLevel.value = data.data.oil_level.value
      oilLevel.status = data.data.oil_level.status
    }
    
    // 更新油温数据
    if (data.data?.oil_temperature) {
      oilTemperature.value = data.data.oil_temperature.value
      oilTemperature.status = data.data.oil_temperature.status
    }
    
    // 更新SF₆浓度数据
    if (data.data?.sf6_concentration) {
      sf6Concentration.value = data.data.sf6_concentration.value
      sf6Concentration.status = data.data.sf6_concentration.status
    }
    
    // 更新环境温湿度数据
    if (data.data?.environment) {
      if (data.data.environment.temperature) {
        environment.temperature.value = data.data.environment.temperature.value
        environment.temperature.status = data.data.environment.temperature.status
      }
      if (data.data.environment.humidity) {
        environment.humidity.value = data.data.environment.humidity.value
        environment.humidity.status = data.data.environment.humidity.status
      }
    }
    
    // 更新温度数据
    if (data.data?.winding_temperature) {
      windingTemperature.value = data.data.winding_temperature.value
      windingTemperature.status = data.data.winding_temperature.status
    }
    if (data.data?.core_temperature) {
      coreTemperature.value = data.data.core_temperature.value
      coreTemperature.status = data.data.core_temperature.status
    }
    if (data.data?.joint_temperature) {
      jointTemperature.value = data.data.joint_temperature.value
      jointTemperature.status = data.data.joint_temperature.status
    }
    
    // 更新压力数据
    if (data.data?.sf6_pressure) {
      sf6Pressure.value = data.data.sf6_pressure.value
      sf6Pressure.status = data.data.sf6_pressure.status
    }
    if (data.data?.oil_pressure) {
      oilPressure.value = data.data.oil_pressure.value
      oilPressure.status = data.data.oil_pressure.status
    }
    
    return true
  } catch (error) {
    // API调用失败时，使用模拟数据更新
    updateSensorDataFromMock()
    return false
  }
}
}

// 模拟传感器数据更新（API不可用时的备份）
function updateSensorDataFromMock() {
  // 模拟油中气体数据波动
  oilGasData.forEach(item => {
    const fluctuation = (Math.random() - 0.5) * 2
    item.value = Math.max(0, Math.min(200, parseFloat((item.value + fluctuation).toFixed(1))))
    item.status = item.value < 100 ? '正常' : '警告'
  })
  
  // 模拟油位数据
  oilLevel.value = parseFloat((68.5 + (Math.random() - 0.5) * 2).toFixed(1))
  oilLevel.status = oilLevel.value >= 20 && oilLevel.value <= 90 ? 'normal' : 'abnormal'
  
  // 模拟油温数据
  oilTemperature.value = parseFloat((42.3 + (Math.random() - 0.5) * 1).toFixed(1))
  oilTemperature.status = oilTemperature.value <= 80 ? 'normal' : 'abnormal'
  
  // 模拟SF₆浓度数据
  sf6Concentration.value = parseFloat((35 + (Math.random() - 0.5) * 5).toFixed(0))
  sf6Concentration.status = sf6Concentration.value <= 100 ? 'normal' : 'abnormal'
  
  // 模拟环境温湿度数据
  environment.temperature.value = parseFloat((25.8 + (Math.random() - 0.5) * 2).toFixed(1))
  environment.temperature.status = environment.temperature.value >= 10 && environment.temperature.value <= 35 ? 'normal' : 'abnormal'
  
  environment.humidity.value = parseFloat((62.3 + (Math.random() - 0.5) * 5).toFixed(1))
  environment.humidity.status = environment.humidity.value >= 30 && environment.humidity.value <= 80 ? 'normal' : 'abnormal'
  
  // 模拟温度数据
  windingTemperature.value = parseFloat((58.6 + (Math.random() - 0.5) * 2).toFixed(1))
  windingTemperature.status = windingTemperature.value <= 100 ? 'normal' : 'abnormal'
  
  coreTemperature.value = parseFloat((52.1 + (Math.random() - 0.5) * 2).toFixed(1))
  coreTemperature.status = coreTemperature.value <= 90 ? 'normal' : 'abnormal'
  
  jointTemperature.value = parseFloat((48.3 + (Math.random() - 0.5) * 3).toFixed(1))
  jointTemperature.status = jointTemperature.value <= 95 ? 'normal' : 'abnormal'
  
  // 模拟压力数据
  sf6Pressure.value = parseFloat((0.45 + (Math.random() - 0.5) * 0.05).toFixed(3))
  sf6Pressure.status = sf6Pressure.value >= 0.3 && sf6Pressure.value <= 0.6 ? 'normal' : 'abnormal'
  
  oilPressure.value = parseFloat((0.82 + (Math.random() - 0.5) * 0.05).toFixed(3))
  oilPressure.status = oilPressure.value >= 0.5 && oilPressure.value <= 1.2 ? 'normal' : 'abnormal'
  
  // 更新时间戳
  const now = new Date()
  sensorUpdateTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  })
}

// 手动刷新传感器数据
async function refreshSensorData() {
  await fetchSensorData()
}

// 从API获取数据源列表
async function fetchDataSources() {
  try {
    const response = await axios.get('/api/sources', {
      baseURL: 'http://localhost:8080'
    })
    if (response.data?.sources) {
      sources.splice(0, sources.length, ...response.data.sources)
    }
  } catch (error) {
    // 使用本地数据源
  }
}

async function pingBackend() {
  try {
    const { data } = await axios.get(`${backendUrl}/health`)
    backendOk.value = !!data?.ok
    backendMsg.value = data?.message || 'ok'
  } catch (e: any) {
    backendOk.value = false
    backendMsg.value = '不可用'
  }
}

async function ensurePermission() {
  try {
    await navigator.mediaDevices.getUserMedia({ video: true })
  } catch (e) {
    ElMessage.error('需要摄像头权限以检测设备')
  }
}

async function loadDevices() {
  if (sourceType.value !== 'camera') return
  loadingDevices.value = true
  try {
    await ensurePermission()
    const devices = await navigator.mediaDevices.enumerateDevices()
    const list = devices
      .filter(d => d.kind === 'videoinput')
      .map(d => ({ label: d.label || `摄像头(${d.deviceId.slice(0,6)})`, deviceId: d.deviceId }))
    cameras.value = list
    if (!currentDeviceId.value && list.length > 0) {
      await switchCamera(list[0])
    }
  } catch (e) {
    ElMessage.error('获取摄像头列表失败')
  } finally {
    loadingDevices.value = false
  }
}

function constraintsFor(deviceId: string): MediaStreamConstraints {
  const [w, h] = preferredResolution.value.split('x').map(Number)
  return {
    video: {
      deviceId: { exact: deviceId },
      width: { ideal: w },
      height: { ideal: h },
      frameRate: { ideal: preferredFps.value },
    },
    audio: false,
  }
}

async function switchCamera(item: CameraItem) {
  if (!item?.deviceId) return
  isSwitching.value = true
  currentDeviceId.value = item.deviceId
  currentCameraLabel.value = item.label
  try {
    await startStream()
  } catch (e) {
    ElMessage.error('切换摄像头失败')
  } finally {
    isSwitching.value = false
  }
}

function onSourceTypeChange() {
  stopAnalysis()
  stopStream()
  detections.value = []
  masks.value = null
  analysis.total = 0
  analysis.counts = {}
}

function onPickFile(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files && input.files[0]
  if (!file) return
  const url = URL.createObjectURL(file)
  fileUrl.value = url
  if (videoRef.value) {
    videoRef.value.srcObject = null
    videoRef.value.src = url
    videoRef.value.play()
  }
}

async function startStream() {
  if (sourceType.value !== 'camera') return
  try {
    stopStream()
    const deviceId = currentDeviceId.value
    if (!deviceId) return
    const c = constraintsFor(deviceId)
    mediaStream = await navigator.mediaDevices.getUserMedia(c)
    if (!videoRef.value) return
    videoRef.value.srcObject = mediaStream
    videoRef.value.src = ''
    await videoRef.value.play()
    await nextTick()
    updateVideoMetrics()
  } catch (e) {
    ElMessage.error('打开视频流失败，请检查权限或设备状态')
  }
}

function stopStream() {
  try {
    if (mediaStream) {
      mediaStream.getTracks().forEach(t => t.stop())
      mediaStream = null
    }
    if (videoRef.value) {
      videoRef.value.srcObject = null
      videoRef.value.src = ''
    }
    if (fileUrl.value) {
      URL.revokeObjectURL(fileUrl.value)
      fileUrl.value = null
    }
  } catch {}
}

function onSelectCamera(row: CameraItem) {
  switchCamera(row)
}

function updateVideoMetrics() {
  const v = videoRef.value
  if (!v) return
  metrics.width = v.videoWidth
  metrics.height = v.videoHeight
}

async function doInference(c: HTMLCanvasElement) {
  if (!aiEnabled.value || inferBusy.value || !backendOk.value) return
  inferBusy.value = true
  try {
    // Downscale for bandwidth/perf
    const tw = Math.min(640, c.width)
    const th = Math.round(c.height * (tw / c.width))
    const tmp = document.createElement('canvas')
    tmp.width = tw
    tmp.height = th
    const tctx = tmp.getContext('2d')!
    tctx.drawImage(c, 0, 0, tw, th)
    const b64 = tmp.toDataURL('image/jpeg', 0.6)

    const t0 = performance.now()
    const { data } = await axios.post(`${backendUrl}/infer`, {
      image: b64,
      options: { conf: 0.25, iou: 0.45, task: 'auto' },
    })
    const t1 = performance.now()
    inferLatency.value = t1 - t0
    inferFps.value = 1000 / Math.max(1, (t1 - lastInferTick))
    lastInferTick = t1

    if (data?.ok) {
      detections.value = data.detections || []
      masks.value = data.masks || null
      analysis.total = data.analysis?.total || 0
      analysis.counts = data.analysis?.counts || {}
    } else {
      // keep last boxes but update status
    }
  } catch (e) {
    // swallow
  } finally {
    inferBusy.value = false
  }
}

function drawOverlay(ctx: CanvasRenderingContext2D) {
  // draw detections
  if (!detections.value?.length) return
  ctx.save()
  ctx.lineWidth = 2
  ctx.font = '14px sans-serif'
  detections.value.forEach((d: any) => {
    const { x1, y1, x2, y2 } = d.box
    ctx.strokeStyle = '#00e5ff'
    ctx.fillStyle = 'rgba(0, 229, 255, 0.15)'
    ctx.beginPath()
    ctx.rect(x1, y1, x2 - x1, y2 - y1)
    ctx.stroke()

    const label = `${d.label || d.cls} ${(d.conf*100).toFixed(1)}%`
    const tw = ctx.measureText(label).width + 8
    ctx.fillStyle = '#00e5ff'
    ctx.fillRect(x1, Math.max(0, y1 - 18), tw, 18)
    ctx.fillStyle = '#001018'
    ctx.fillText(label, x1 + 4, Math.max(12, y1 - 4))
  })
  ctx.restore()
}

function analyzeFrame() {
  const v = videoRef.value
  const c = canvasRef.value
  if (!v || !c) return

  // 使画布匹配视频尺寸
  if (c.width !== v.videoWidth || c.height !== v.videoHeight) {
    c.width = v.videoWidth
    c.height = v.videoHeight
    metrics.width = v.videoWidth
    metrics.height = v.videoHeight
  }

  const ctx = c.getContext('2d')!
  ctx.drawImage(v, 0, 0, c.width, c.height)
  const frame = ctx.getImageData(0, 0, c.width, c.height)
  const data = frame.data

  // 计算平均亮度与简单运动（帧差）
  let sum = 0
  let motion = 0
  if (lastFrame) {
    const prev = lastFrame.data
    for (let i = 0; i < data.length; i += 4) {
      const y = 0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]
      sum += y
      const dy = Math.abs(data[i] - prev[i]) + Math.abs(data[i + 1] - prev[i + 1]) + Math.abs(data[i + 2] - prev[i + 2])
      motion += dy
    }
  } else {
    for (let i = 0; i < data.length; i += 4) {
      const y = 0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]
      sum += y
    }
  }
  metrics.brightness = sum / (data.length / 4)
  metrics.motion = motion / (data.length / 4)
  lastFrame = frame

  // AI 推理（节流）
  const now = performance.now()
  const minInterval = 150 // ms
  if (aiEnabled.value && (now - lastInferTick >= minInterval)) {
    doInference(c)
    lastInferTick = now
  }

  // 叠加画框
  drawOverlay(ctx)

  // FPS 估计
  frames++
  if (now - lastTick >= 1000) {
    metrics.fps = frames * 1000 / (now - lastTick)
    frames = 0
    lastTick = now
  }

  rafId = requestAnimationFrame(analyzeFrame)
}

function startAnalysis() {
  if (!videoRef.value) return
  isAnalyzing.value = true
  analyzeFrame()
}

function stopAnalysis() {
  isAnalyzing.value = false
  if (rafId) cancelAnimationFrame(rafId)
  rafId = null
}

async function restartStream() {
  if (sourceType.value === 'camera' && currentDeviceId.value) {
    await startStream()
  }
}

onMounted(async () => {
  await pingBackend()
  setInterval(pingBackend, 5000)
  if (sourceType.value === 'camera') {
    await loadDevices()
  }
  
  // 获取数据源列表
  await fetchDataSources()
  
  // 初始化传感器数据
  await fetchSensorData()
  
  // 根据不同数据类型设置不同的更新周期，从API获取实时数据
  // 对于高频更新的数据（≤1分钟），设置较短的更新间隔
  setInterval(async () => {
    await fetchSensorData('oil_temperature')
    await fetchSensorData('core_temperature')
    await fetchSensorData('oil_pressure')
    await fetchSensorData('joint_temperature')
    await fetchSensorData('oil_level')
  }, 60000) // 1分钟
  
  // 对于中频更新的数据（≤5分钟）
  setInterval(async () => {
    await fetchSensorData('environment')
  }, 300000) // 5分钟
  
  // 对于低频更新的数据（≤10分钟）
  setInterval(async () => {
    await fetchSensorData('sf6_concentration')
    await fetchSensorData('sf6_pressure')
    await fetchSensorData('winding_temperature')
  }, 600000) // 10分钟
  
  // 油中溶解气体数据（≤1小时）
  setInterval(async () => {
    await fetchSensorData('oil_gas')
  }, 3600000) // 1小时
})

onBeforeUnmount(() => {
  stopAnalysis()
  stopStream()
})
</script>

<style scoped>
.page {
  padding: 12px;
  background-color: #012136;
  color: #ffffff;
  min-height: 100vh;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #ffffff;
}
.list-footer { 
  margin-top: 8px; 
  color: #ffffff;
}
.video-wrap { 
  position: relative; 
  width: 100%; 
  background: #012136;
}
.video { 
  width: 100%; 
  max-height: 480px; 
  display: block; 
  object-fit: contain;
}
.overlay { 
  position: absolute; 
  left: 0; 
  top: 0; 
  width: 100%; 
  height: 100%; 
  pointer-events: none; 
}
.controls { 
  margin-top: 8px; 
  display: flex; 
  gap: 8px; 
  color: #ffffff;
}

/* AI服务信息样式 */
.ai-service-info {
  padding: 16px 0;
}

.ai-service-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid #024a70;
  transition: background-color 0.3s ease;
}

.ai-service-item:hover {
  background-color: #023c5a;
}

.ai-service-item:last-child {
  border-bottom: none;
}

.ai-label {
  font-size: 14px;
  color: #a3c8e0;
  font-weight: 500;
  width: 80px;
}

.ai-value {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex: 1;
}

/* 指标显示样式 - 更加明显和突出 */
.metric-item {
  padding: 16px;
  background-color: #023c5a;
  border-radius: 8px;
  border: 1px solid #024a70;
  text-align: center;
  transition: all 0.3s ease;
}

.metric-item:hover {
  background-color: #024a70;
  border-color: #409eff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
}

.metric-label {
  font-size: 14px;
  color: #a3c8e0;
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.metric-value {
  font-size: 24px;
  font-weight: bold;
  color: #ffffff;
  font-family: 'Courier New', monospace;
  text-shadow: 0 0 8px rgba(255, 255, 255, 0.3);
}

/* 传感器数据卡片样式 */
.sensor-card {
  background-color: #012136;
  border: 1px solid #024a70;
  height: 100%;
}

.sensor-header {
  font-size: 16px;
  font-weight: bold;
  color: #a3c8e0;
}

.sensor-metric {
  text-align: center;
  padding: 16px 0;
}

.sensor-value {
  font-size: 32px;
  font-weight: bold;
  color: #ffffff;
  font-family: 'Courier New', monospace;
  margin-bottom: 8px;
  text-shadow: 0 0 12px rgba(64, 158, 255, 0.5);
}

.sensor-label {
  font-size: 16px;
  color: #a3c8e0;
  margin-bottom: 12px;
}

.sensor-range,
.sensor-precision {
  font-size: 12px;
  color: #a3c8e0;
  margin-bottom: 4px;
}

.sensor-status {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 14px;
  font-weight: bold;
  margin-top: 8px;
}

.sensor-status.normal {
  background-color: rgba(103, 194, 58, 0.2);
  color: #67c23a;
}

.sensor-status.abnormal {
  background-color: rgba(245, 108, 108, 0.2);
  color: #f56c6c;
}

.sensor-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 8px;
  margin-top: 8px;
  border-top: 1px solid #024a70;
  font-size: 12px;
  color: #a3c8e0;
}

.update-time,
.update-cycle,
.signal-type,
.feature {
  flex: 1;
  text-align: center;
}

/* 标签页样式覆盖 */
:deep(.el-tabs__nav) {
  background-color: #012136;
}

:deep(.el-tabs__content) {
  padding: 16px;
}

:deep(.el-tabs__item.is-active) {
  color: #409eff !important;
}

:deep(.el-tabs__active-bar) {
  background-color: #409eff;
}

/* Element Plus 组件样式覆盖 */
:deep(.el-card) {
  background-color: #012136;
  border: 1px solid #024a70;
  color: #a3c8e0;
}
:deep(.el-card__header) {
  background-color: #012136;
  border-bottom: 1px solid #024a70;
  color: #a3c8e0;
}
:deep(.el-card__body) {
  background-color: #012136;
  color: #a3c8e0;
}
:deep(.el-form-item__label) {
  color: #a3c8e0 !important;
}
:deep(.el-radio-button__inner) {
  background-color: #012136;
  border-color: #024a70;
  color: #a3c8e0;
}
:deep(.el-radio-button__orig-radio:checked+.el-radio-button__inner) {
  background-color: #409eff;
  border-color: #409eff;
  color: #ffffff;
}
:deep(.el-table) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-table th) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
  border-bottom: 1px solid #024a70;
}
:deep(.el-table tr) {
  color: #a3c8e0 !important;
}
:deep(.el-table--striped .el-table__body tr.el-table__row--striped) {
  background-color: #023c5a !important;
}
:deep(.el-table__body tr:hover>td) {
  background-color: #024a70 !important;
}
:deep(.el-table__row) {
  background-color: #012136 !important;
}
:deep(.el-table__cell) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-slider__runway) {
  background-color: #024a70;
}
:deep(.el-slider__bar) {
  background-color: #409eff;
}
:deep(.el-slider__button) {
  border-color: #409eff;
}
:deep(.el-select) {
  --el-select-input-bg-color: #012136;
  --el-select-input-border-color: #024a70;
  --el-select-input-text-color: #a3c8e0;
}
:deep(.el-input__wrapper) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-input__inner) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-empty) {
  --el-empty-fill-color-0: #012136;
  --el-empty-fill-color-1: #012136;
  --el-empty-text-color: #a3c8e0;
}
:deep(.el-descriptions) {
  background-color: #012136;
  color: #a3c8e0;
}
:deep(.el-descriptions__label) {
  color: #a3c8e0 !important;
  font-weight: 500;
}
:deep(.el-alert__title) {
  color: #a3c8e0 !important;
}
:deep(.el-alert) {
  background-color: #012136 !important;
  border-color: #024a70 !important;
  color: #a3c8e0 !important;
}
:deep(.el-divider) {
  background-color: #024a70 !important;
}
:deep(.el-button) {
  background-color: #023c5a !important;
  color: #a3c8e0 !important;
  border-color: #024a70 !important;
}
:deep(.el-button:hover) {
  background-color: #024a70 !important;
  border-color: #409eff !important;
}
:deep(.el-tabs) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-tabs__header) {
  background-color: #012136 !important;
  border-bottom-color: #024a70 !important;
}
:deep(.el-tabs__tab) {
  color: #a3c8e0 !important;
}
:deep(.el-tabs__tab.is-active) {
  color: #ffffff !important;
}
:deep(.el-tabs__content) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-dialog) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-dialog__header) {
  background-color: #012136 !important;
  border-bottom-color: #024a70 !important;
}
:deep(.el-dialog__title) {
  color: #a3c8e0 !important;
}
:deep(.el-dialog__body) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-dialog__footer) {
  background-color: #012136 !important;
  border-top-color: #024a70 !important;
}
:deep(.el-checkbox__label) {
  color: #a3c8e0 !important;
}
:deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background-color: #409eff !important;
  border-color: #409eff !important;
}
:deep(.el-loading-mask) {
  background-color: rgba(1, 33, 54, 0.8) !important;
}
:deep(.el-loading-text) {
  color: #a3c8e0 !important;
}
</style>