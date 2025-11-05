<template>
  <div class="page">
    <el-row :gutter="12">
      <el-col :span="10">
        <el-card shadow="hover">
          <template #header>热成像图像子模块</template>
          <el-form label-width="120px" size="small">
            <el-form-item label="上传热成像">
              <input type="file" accept="image/*" @change="onPickImage" />
            </el-form-item>
            <el-form-item label="分辨率目标">
              <el-tag :type="pixels >= requiredPixels ? 'success' : 'warning'">{{ width }}x{{ height }}（{{ pixels.toLocaleString() }}）</el-tag>
              <el-text style="margin-left:8px" type="info">≥{{ (requiredPixels/1_000_000).toFixed(1) }}MP</el-text>
            </el-form-item>
            <el-form-item label="低照度/低温差">
              <el-tag :type="contrastOk ? 'success' : 'warning'">{{ contrastOk ? '通过' : '增强建议' }}</el-tag>
              <el-text style="margin-left:8px" type="info">依据伪彩对比度评估</el-text>
            </el-form-item>
            <el-form-item label="编码支持">
              <el-tag :type="codecSupport.h264 ? 'success' : 'danger'">H.264 {{ codecSupport.h264 ? '支持' : '不支持' }}</el-tag>
              <el-tag style="margin-left:8px" :type="codecSupport.h265 ? 'success' : 'warning'">H.265 {{ codecSupport.h265 ? '支持' : '不支持' }}</el-tag>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
      <el-col :span="14">
        <el-card shadow="hover">
          <template #header>热成像伪彩预览</template>
          <div class="preview">
            <canvas ref="canvasRef" class="canvas" />
            <el-empty v-if="!imgUrl" description="请上传热图" />
          </div>
          <el-descriptions :column="2" size="small" border style="margin-top:8px">
            <el-descriptions-item label="平均亮度">{{ brightness.toFixed(2) }}</el-descriptions-item>
            <el-descriptions-item label="对比度">{{ contrast.toFixed(2) }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'

const canvasRef = ref<HTMLCanvasElement | null>(null)
const imgUrl = ref<string | null>(null)
const width = ref(0)
const height = ref(0)
const pixels = ref(0)
const brightness = ref(0)
const contrast = ref(0)
const contrastOk = ref(true)
const requiredPixels = 4_000_000
const codecSupport = reactive({ h264: false, h265: false })

function falseColorMap(v: number) {
  const r = Math.max(0, Math.min(255, 255 * Math.sin(1.5 * v)))
  const g = Math.max(0, Math.min(255, 255 * Math.sin(1.5 * v + 2)))
  const b = Math.max(0, Math.min(255, 255 * Math.sin(1.5 * v + 4)))
  return [r, g, b]
}

function onPickImage(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files && input.files[0]
  if (!file) return
  const url = URL.createObjectURL(file)
  imgUrl.value = url
  const img = new Image()
  img.onload = () => {
    width.value = img.naturalWidth
    height.value = img.naturalHeight
    pixels.value = width.value * height.value
    const c = canvasRef.value!
    c.width = width.value
    c.height = height.value
    const ctx = c.getContext('2d')!
    ctx.drawImage(img, 0, 0)
    const data = ctx.getImageData(0, 0, c.width, c.height)
    // 计算亮度与对比度
    let sum = 0
    let sumSq = 0
    for (let i = 0; i < data.data.length; i += 4) {
      const y = 0.2126 * data.data[i] + 0.7152 * data.data[i + 1] + 0.0722 * data.data[i + 2]
      sum += y
      sumSq += y * y
    }
    const n = data.data.length / 4
    const mean = sum / n
    const std = Math.sqrt((sumSq / n) - mean * mean)
    brightness.value = mean
    contrast.value = std
    contrastOk.value = std >= 20
    // 简单伪彩可视化（基于亮度归一化）
    const out = ctx.createImageData(c.width, c.height)
    for (let i = 0; i < n; i++) {
      const y = 0.2126 * data.data[i * 4] + 0.7152 * data.data[i * 4 + 1] + 0.0722 * data.data[i * 4 + 2]
      const v = Math.max(0, Math.min(1, (y - mean) / (std + 1e-6) * 0.25 + 0.5))
      const [r, g, b] = falseColorMap(v)
      out.data[i * 4] = r
      out.data[i * 4 + 1] = g
      out.data[i * 4 + 2] = b
      out.data[i * 4 + 3] = 255
    }
    ctx.putImageData(out, 0, 0)
  }
  img.src = url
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
</script>

<style scoped>
.page { padding: 12px; background-color: #012136; color: #a3c8e0; }
.preview { min-height: 240px; background: #012136; display: flex; align-items: center; justify-content: center; position: relative; }
.canvas { max-width: 100%; max-height: 360px; }
:deep(.el-card) { background-color: #012136; border-color: #024a70; }
:deep(.el-card__header) { background-color: #012136; border-color: #024a70; color: #a3c8e0; }
:deep(.el-form-item__label) { color: #a3c8e0; }
:deep(.el-text) { color: #a3c8e0 !important; }
:deep(.el-empty__text) { color: #a3c8e0; }
:deep(.el-tag) { color: #FFFFFF; }
:deep(.el-descriptions) { color: #a3c8e0; }
:deep(.el-descriptions__label) { color: #a3c8e0; }
:deep(.el-descriptions__content) { color: #a3c8e0; }
:deep(.el-descriptions__border-inner) { border-color: #024a70; }
</style>