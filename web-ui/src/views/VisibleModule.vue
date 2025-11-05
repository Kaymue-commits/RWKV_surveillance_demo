<template>
  <div class="page">
    <el-row :gutter="12">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>可见光图像子模块</template>
          <el-form label-width="120px" size="small">
            <el-form-item label="上传图像(≥4MP)">
              <input type="file" accept="image/*" @change="onPickImage" />
            </el-form-item>
            <el-form-item label="分辨率">
              <el-tag :type="imagePixels >= requiredPixels ? 'success' : 'warning'">
                {{ imageWidth }}x{{ imageHeight }}（像素 {{ imagePixels.toLocaleString() }}）
              </el-tag>
              <el-text style="margin-left:8px" type="info">目标≥{{ (requiredPixels/1_000_000).toFixed(1) }}MP</el-text>
            </el-form-item>
            <el-form-item label="低照度适应">
              <el-tag :type="lowLightOk ? 'success' : 'warning'">{{ lowLightOk ? '通过' : '建议补光' }}</el-tag>
              <el-text style="margin-left:8px" type="info">依据平均亮度估计</el-text>
            </el-form-item>
            <el-form-item label="编码支持">
              <el-tag :type="codecSupport.h264 ? 'success' : 'danger'">H.264 {{ codecSupport.h264 ? '支持' : '不支持' }}</el-tag>
              <el-tag style="margin-left:8px" :type="codecSupport.h265 ? 'success' : 'warning'">H.265 {{ codecSupport.h265 ? '支持' : '不支持' }}</el-tag>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>图像预览与分析</template>
          <div class="preview">
            <img v-if="imgUrl" :src="imgUrl" class="img" />
            <el-empty v-else description="请上传图像" />
          </div>
          <el-descriptions :column="2" size="small" border style="margin-top:8px">
            <el-descriptions-item label="平均亮度">{{ brightness.toFixed(2) }}</el-descriptions-item>
            <el-descriptions-item label="达标状态">{{ imagePixels >= requiredPixels ? '分辨率达标' : '需≥4MP' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'

const imgUrl = ref<string | null>(null)
const imageWidth = ref(0)
const imageHeight = ref(0)
const brightness = ref(0)
const requiredPixels = 4_000_000
const imagePixels = ref(0)
const lowLightOk = ref(true)
const codecSupport = reactive({ h264: false, h265: false })

function onPickImage(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files && input.files[0]
  if (!file) return
  const url = URL.createObjectURL(file)
  imgUrl.value = url
  const img = new Image()
  img.onload = () => {
    imageWidth.value = img.naturalWidth
    imageHeight.value = img.naturalHeight
    imagePixels.value = imageWidth.value * imageHeight.value
    // brightness
    const c = document.createElement('canvas')
    c.width = img.naturalWidth
    c.height = img.naturalHeight
    const ctx = c.getContext('2d')!
    ctx.drawImage(img, 0, 0)
    const data = ctx.getImageData(0, 0, c.width, c.height).data
    let sum = 0
    for (let i = 0; i < data.length; i += 4) {
      const y = 0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]
      sum += y
    }
    brightness.value = sum / (data.length / 4)
    lowLightOk.value = brightness.value >= 40 // 简单阈值
  }
  img.src = url
}

async function checkCodecs() {
  try {
    const api: any = (navigator as any).mediaCapabilities
    if (!api || !api.decodingInfo) {
      codecSupport.h264 = true // 保守判断浏览器广泛支持H.264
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
.preview { min-height: 240px; background: #012136; display: flex; align-items: center; justify-content: center; }
.img { max-width: 100%; max-height: 360px; }
:deep(.el-card) { background-color: #012136; border-color: #024a70; }
:deep(.el-card__header) { background-color: #012136; border-color: #024a70; color: #a3c8e0; }
:deep(.el-form-item__label) { color: #a3c8e0; }
:deep(.el-text) { color: #a3c8e0 !important; }
:deep(.el-empty__text) { color: #a3c8e0; }
:deep(.el-tag) { color: #ffffff; }
:deep(.el-descriptions__label) { color: #a3c8e0; }
:deep(.el-descriptions__content) { color: #a3c8e0; }
:deep(.el-descriptions__border-inner) { border-color: #024a70; }
</style>