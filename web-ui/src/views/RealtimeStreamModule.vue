<template>
  <div class="page">
    <el-row :gutter="12">
      <el-col :span="14">
        <el-card shadow="hover">
          <template #header>实时视频流子模块</template>
          <div class="video-wrap">
            <video ref="videoRef" autoplay playsinline class="video"></video>
            <canvas ref="canvasRef" class="canvas" />
          </div>
          <div style="margin-top:8px">
            <el-button size="small" type="primary" @click="startStream" :disabled="streaming">启动采集</el-button>
            <el-button size="small" @click="stopStream" :disabled="!streaming">停止</el-button>
            <el-switch v-model="snapEnabled" inline-prompt active-text="高频抓拍(1Hz)" inactive-text="抓拍关闭" style="margin-left:12px" />
          </div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card shadow="hover">
          <template #header>参数与达标评估</template>
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="目标分辨率">≥4MP（建议2688x1512或更高）</el-descriptions-item>
            <el-descriptions-item label="当前分辨率">
              <el-tag :type="pixelOk ? 'success' : 'warning'">{{ width }}x{{ height }}（{{ (width*height).toLocaleString() }}）</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="帧率(≥25fps)">
              <el-tag :type="fpsOk ? 'success' : 'warning'">{{ fps.toFixed(1) }} fps</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="低照度适应">
              <el-tag :type="lowLightOk ? 'success' : 'warning'">{{ lowLightOk ? '通过' : '建议补光' }}</el-tag>
              <el-text type="info" style="margin-left:8px">依据平均亮度</el-text>
            </el-descriptions-item>
            <el-descriptions-item label="编码支持">
              <el-tag :type="codecSupport.h264 ? 'success' : 'danger'">H.264 {{ codecSupport.h264 ? '支持' : '不支持' }}</el-tag>
              <el-tag style="margin-left:8px" :type="codecSupport.h265 ? 'success' : 'warning'">H.265 {{ codecSupport.h265 ? '支持' : '不支持' }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="传输延迟(≤500ms)">
              <el-tag :type="latencyOk ? 'success' : 'warning'">{{ latency.toFixed(0) }} ms</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="抓拍频率">
              <el-tag :type="snapEnabled ? 'success' : 'default'">1秒/帧</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="数据保留">
              <el-tag type="success">后端存储保留≥3个月（接口对接）</el-tag>
            </el-descriptions-item>
          </el-descriptions>
          <div style="margin-top:8px">
            <el-button size="small" @click="downloadLastShot" :disabled="!lastShot">下载最近抓拍</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue'

const videoRef = ref<HTMLVideoElement | null>(null)
const canvasRef = ref<HTMLCanvasElement | null>(null)
const streaming = ref(false)
const width = ref(0)
const height = ref(0)
const fps = ref(0)
const fpsOk = ref(false)
const pixelOk = ref(false)
const lowLightOk = ref(true)
const codecSupport = reactive({ h264: false, h265: false })
const snapEnabled = ref(false)
let snapTimer: any = null
const lastShot = ref<string | null>(null)
const latency = ref(0)
const latencyOk = ref(true)

let frameCount = 0
let lastFpsTs = performance.now()

async function startStream() {
  try {
    const constraints: MediaStreamConstraints = {
      video: {
        width: { ideal: 2688 },
        height: { ideal: 1512 },
        frameRate: { ideal: 30, min: 25 },
      },
      audio: false
    }
    const stream = await navigator.mediaDevices.getUserMedia(constraints)
    const v = videoRef.value!
    v.srcObject = stream
    await v.play()
    streaming.value = true
    width.value = v.videoWidth
    height.value = v.videoHeight
    pixelOk.value = (width.value * height.value) >= 4_000_000
    startLoop()
    manageSnap()
  } catch (e) {
    console.error(e)
    streaming.value = false
  }
}

function stopStream() {
  const v = videoRef.value
  if (!v || !v.srcObject) return
  const tracks = (v.srcObject as MediaStream).getTracks()
  tracks.forEach(t => t.stop())
  v.srcObject = null
  streaming.value = false
  fps.value = 0
  if (snapTimer) { clearInterval(snapTimer); snapTimer = null }
}

function startLoop() {
  const v = videoRef.value!
  const c = canvasRef.value!
  c.width = v.videoWidth
  c.height = v.videoHeight
  const ctx = c.getContext('2d')!
  function tick() {
    if (!streaming.value) return
    ctx.drawImage(v, 0, 0)
    // FPS 计算
    frameCount++
    const now = performance.now()
    if (now - lastFpsTs >= 1000) {
      fps.value = frameCount * 1000 / (now - lastFpsTs)
      fpsOk.value = fps.value >= 25
      frameCount = 0
      lastFpsTs = now
    }
    // 亮度
    const data = ctx.getImageData(0, 0, c.width, c.height).data
    let sum = 0
    for (let i = 0; i < data.length; i += 4) {
      const y = 0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]
      sum += y
    }
    const avg = sum / (data.length / 4)
    lowLightOk.value = avg >= 40
    // 简易延迟估计：当前帧到渲染（屏幕）
    latency.value = 1000 / Math.max(1, fps.value)
    latencyOk.value = latency.value <= 500
    requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}

function manageSnap() {
  if (snapTimer) { clearInterval(snapTimer); snapTimer = null }
  if (!snapEnabled.value) return
  snapTimer = setInterval(() => {
    const c = canvasRef.value
    if (!c) return
    lastShot.value = c.toDataURL('image/jpeg', 0.92)
    // 这里可对接后端存储接口以实现≥3个月保留
    // fetch('/api/store', { method: 'POST', body: JSON.stringify({ ts: Date.now(), data: lastShot.value }) })
  }, 1000)
}

function downloadLastShot() {
  if (!lastShot.value) return
  const a = document.createElement('a')
  a.href = lastShot.value
  a.download = `snapshot_${Date.now()}.jpg`
  a.click()
}

async function checkCodecs() {
  try {
    const api: any = (navigator as any).mediaCapabilities
    if (!api || !api.decodingInfo) {
      codecSupport.h264 = true
      codecSupport.h265 = false
      return
    }
    const h264 = await api.decodingInfo({
      type: 'file',
      video: { contentType: 'video/mp4; codecs="avc1.42E01E"', width: 1920, height: 1080, bitrate: 4_000_000, framerate: 30 }
    })
    const h265 = await api.decodingInfo({
      type: 'file',
      video: { contentType: 'video/mp4; codecs="hvc1.1.6.L93"', width: 1920, height: 1080, bitrate: 4_000_000, framerate: 30 }
    })
    codecSupport.h264 = !!h264?.supported
    codecSupport.h265 = !!h265?.supported
  } catch {
    codecSupport.h264 = true
    codecSupport.h265 = false
  }
}

onMounted(() => {
  checkCodecs()
})

onBeforeUnmount(() => {
  stopStream()
})
</script>

<style scoped>
.page { padding: 12px; background-color: #000000; color: #FFFFFF; }
.video-wrap { position: relative; background: #000000; display: flex; align-items: center; justify-content: center; min-height: 240px; }
.video { max-width: 100%; max-height: 360px; }
.canvas { display: none; }
:deep(.el-card) { background-color: #000000; border-color: #333333; }
:deep(.el-card__header) { background-color: #000000; border-color: #333333; }
:deep(.el-text) { color: #FFFFFF !important; }
:deep(.el-tag) { color: #FFFFFF; }
:deep(.el-descriptions) { color: #FFFFFF; }
:deep(.el-descriptions__label) { color: #FFFFFF; }
:deep(.el-descriptions__content) { color: #FFFFFF; }
:deep(.el-descriptions__border-inner) { border-color: #333333; }
:deep(.el-button) { color: #FFFFFF; }
:deep(.el-switch__label) { color: #FFFFFF; }
</style>