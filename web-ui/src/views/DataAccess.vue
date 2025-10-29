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
        <el-table-column prop="type" label="类型" width="120" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column prop="fps" label="帧率" width="100" />
        <el-table-column prop="resolution" label="分辨率" />
        <el-table-column prop="protocol" label="协议/格式" />
        <el-table-column prop="latency" label="延迟" width="100" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onBeforeUnmount, nextTick, computed } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

interface CameraItem { label: string; deviceId: string }

const sourceType = ref<'camera'|'file'>('camera')
const fileUrl = ref<string | null>(null)

const backendUrl = 'http://localhost:8000'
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

const sources = [
  { name: '摄像头-浏览器源', type: '视频', status: '在线', fps: '≈30', resolution: '自适应', protocol: 'WebRTC/MediaStream', latency: '低' },
  { name: '油温-01', type: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'MQTT/JSON', latency: '—' },
  { name: 'SF₆浓度-03', type: '传感', status: '在线', fps: '-', resolution: '-', protocol: 'Modbus/XML', latency: '—' },
]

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
})

onBeforeUnmount(() => {
  stopAnalysis()
  stopStream()
})
</script>

<style scoped>
.page {
  padding: 12px;
  background-color: #000000;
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
  background: #000000;
}
.video { 
  width: 100%; 
  max-height: 480px; 
  display: block; 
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
  border-bottom: 1px solid #222;
  transition: background-color 0.3s ease;
}

.ai-service-item:hover {
  background-color: #111;
}

.ai-service-item:last-child {
  border-bottom: none;
}

.ai-label {
  font-size: 14px;
  color: #999;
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
  background-color: #111;
  border-radius: 8px;
  border: 1px solid #333;
  text-align: center;
  transition: all 0.3s ease;
}

.metric-item:hover {
  background-color: #1a1a1a;
  border-color: #409eff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
}

.metric-label {
  font-size: 14px;
  color: #999;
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

/* Element Plus 组件样式覆盖 - 全部使用纯黑色背景和纯白色文本 */
:deep(.el-card) {
  background-color: #000000;
  border: 1px solid #444444;
  color: #ffffff;
}
:deep(.el-card__header) {
  background-color: #000000;
  border-bottom: 1px solid #444444;
  color: #ffffff;
}
:deep(.el-card__body) {
  background-color: #000000;
  color: #ffffff;
}
:deep(.el-form-item__label) {
  color: #ffffff !important;
}
:deep(.el-radio-button__inner) {
  background-color: #000000;
  border-color: #444444;
  color: #ffffff;
}
:deep(.el-radio-button__orig-radio:checked+.el-radio-button__inner) {
  background-color: #409eff;
  border-color: #409eff;
  color: #ffffff;
}
:deep(.el-table) {
  background-color: #000000 !important;
  color: #ffffff !important;
}
:deep(.el-table th) {
  background-color: #000000 !important;
  color: #ffffff !important;
  border-bottom: 1px solid #444444;
}
:deep(.el-table tr) {
  color: #ffffff !important;
}
:deep(.el-table--striped .el-table__body tr.el-table__row--striped) {
  background-color: #000000 !important;
}
:deep(.el-table__body tr:hover>td) {
  background-color: #3a3a3a !important;
}
:deep(.el-table__row) {
  background-color: #000000 !important;
}
:deep(.el-table__cell) {
  background-color: #000000 !important;
  color: #ffffff !important;
}
:deep(.el-slider__runway) {
  background-color: #444444;
}
:deep(.el-slider__bar) {
  background-color: #409eff;
}
:deep(.el-slider__button) {
  border-color: #409eff;
}
:deep(.el-select) {
  --el-select-input-bg-color: #000000;
  --el-select-input-border-color: #444444;
  --el-select-input-text-color: #ffffff;
}
:deep(.el-input__wrapper) {
  background-color: #000000 !important;
  color: #ffffff !important;
}
:deep(.el-input__inner) {
  background-color: #000000 !important;
  color: #ffffff !important;
}
:deep(.el-empty) {
  --el-empty-fill-color-0: #000000;
  --el-empty-fill-color-1: #000000;
  --el-empty-text-color: #ffffff;
}
:deep(.el-descriptions) {
  background-color: #000000;
  color: #ffffff;
}
:deep(.el-descriptions__label) {
  color: #ffffff !important;
  font-weight: 500;
}
:deep(.el-alert__title) {
  color: #ffffff !important;
}
:deep(.el-alert) {
  background-color: #000000 !important;
  border-color: #444444 !important;
  color: #ffffff !important;
}
:deep(.el-divider) {
  background-color: #444444 !important;
}
:deep(.el-button) {
  background-color: #333333 !important;
  color: #ffffff !important;
  border-color: #555555 !important;
}
:deep(.el-button:hover) {
  background-color: #444444 !important;
  border-color: #666666 !important;
}
:deep(.el-tabs) {
  background-color: #000000 !important;
  color: #ffffff !important;
}
:deep(.el-tabs__header) {
  background-color: #000000 !important;
  border-bottom-color: #444444 !important;
}
:deep(.el-tabs__tab) {
  color: #ffffff !important;
}
:deep(.el-tabs__tab.is-active) {
  color: #ffffff !important;
}
:deep(.el-tabs__content) {
  background-color: #000000 !important;
  color: #ffffff !important;
}
:deep(.el-dialog) {
  background-color: #000000 !important;
  color: #ffffff !important;
}
:deep(.el-dialog__header) {
  background-color: #000000 !important;
  border-bottom-color: #444444 !important;
}
:deep(.el-dialog__title) {
  color: #ffffff !important;
}
:deep(.el-dialog__body) {
  background-color: #000000 !important;
  color: #ffffff !important;
}
:deep(.el-dialog__footer) {
  background-color: #000000 !important;
  border-top-color: #444444 !important;
}
:deep(.el-checkbox__label) {
  color: #ffffff !important;
}
:deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background-color: #409eff !important;
  border-color: #409eff !important;
}
:deep(.el-loading-mask) {
  background-color: rgba(0, 0, 0, 0.7) !important;
}
:deep(.el-loading-text) {
  color: #ffffff !important;
}
</style>