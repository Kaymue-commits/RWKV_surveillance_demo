<template>
  <div class="spatial-temporal-alignment">
    <!-- 顶部控制栏 -->
    <div class="control-panel">
      <div class="config-section">
        <h3>配置选项</h3>
        <div class="config-item">
          <label>时间同步模式:</label>
          <select v-model="alignConfig.timeSyncMode">
            <option value="real-time">实时同步</option>
            <option value="manual">手动同步</option>
            <option value="batch">批量对齐</option>
          </select>
        </div>
        <div class="config-item">
          <label>空间坐标系:</label>
          <select v-model="alignConfig.spatialCoordinateSystem">
            <option value="relative">相对坐标</option>
            <option value="absolute">绝对坐标</option>
            <option value="custom">自定义坐标</option>
          </select>
        </div>
        <div class="config-item">
          <label>对齐精度:</label>
          <input type="range" v-model.number="alignConfig.alignmentPrecision" min="0.01" max="1" step="0.01">
          <span>{{ alignConfig.alignmentPrecision }}</span>
        </div>
        <div class="config-item">
          <label>
            <input type="checkbox" v-model="alignConfig.enableRwkvAnalysis">
            启用RWKV分析
          </label>
        </div>
        <div class="config-buttons">
          <button @click="resetConfig" class="btn-secondary">重置配置</button>
          <button @click="applyConfig" :disabled="isProcessing" class="btn-primary">
            {{ isProcessing ? '处理中...' : '应用配置' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 时间轴控制 -->
    <div class="timeline-section">
      <h3>时间轴</h3>
      <div class="timeline-controls">
        <button @click="decreaseTime" class="btn-icon">⏪</button>
        <input 
          type="range" 
          v-model.number="currentTimeIndex" 
          min="0" 
          :max="timePoints.length - 1"
          @input="onTimeChange"
        >
        <button @click="increaseTime" class="btn-icon">⏩</button>
        <span class="time-display">{{ timePoints[currentTimeIndex] || '00:00:00' }}</span>
      </div>
    </div>

    <!-- 图片显示区域 -->
    <div class="image-display-container">
      <h3>时空对齐可视化</h3>
      <div class="image-grid">
        <div 
          v-for="image in displayedImages" 
          :key="image.id"
          class="image-card"
          @click="selectImage(image)"
        >
          <div class="image-header">
            <h4>{{ image.name }}</h4>
            <span class="image-type">{{ getTypeLabel(image.type) }}</span>
          </div>
          <div class="image-wrapper">
            <img 
              :src="getImageUrl(image.path)" 
              :alt="image.name" 
              class="display-image"
              :class="{ 'selected': selectedImage?.id === image.id }"
              @load="onImageLoad(image.id)"
              @error="onImageError(image.id)"
            >
            <div v-if="imageLoading[image.id]" class="image-loader">加载中...</div>
            <div v-if="imageErrors[image.id]" class="image-error">加载失败</div>
          </div>
          <div class="image-info">
            <span>尺寸: {{ imageDimensions[image.id]?.width }}x{{ imageDimensions[image.id]?.height }}</span>
            <span>时间点: {{ currentTimePoints[image.id] || 'N/A' }}</span>
          </div>
          <!-- 空间标记点 -->
          <div v-if="showAlignmentMarkers && selectedImage?.id === image.id" class="alignment-markers">
            <div 
              v-for="(marker, idx) in imageMarkers[image.id] || []" 
              :key="idx"
              class="marker"
              :style="{
                left: marker.x + '%',
                top: marker.y + '%',
                backgroundColor: marker.color
              }"
              :title="marker.label"
            ></div>
          </div>
        </div>
      </div>
    </div>

    <!-- 空间对齐控制面板 -->
    <div v-if="showSpatialControl && selectedImage" class="spatial-control-panel">
      <h3>空间对齐控制</h3>
      <div class="spatial-controls">
        <div class="control-group">
          <label>缩放比例:</label>
          <input type="range" v-model.number="imageZoom" min="0.1" max="3" step="0.1">
          <span>{{ (imageZoom * 100).toFixed(0) }}%</span>
        </div>
        <div class="control-group">
          <label>透明度:</label>
          <input type="range" v-model.number="imageOpacity" min="0.1" max="1" step="0.1">
          <span>{{ (imageOpacity * 100).toFixed(0) }}%</span>
        </div>
        <div class="control-group">
          <label>旋转角度:</label>
          <input type="range" v-model.number="imageRotation" min="0" max="360" step="1">
          <span>{{ imageRotation }}°</span>
        </div>
        <button @click="resetImageTransform" class="btn-secondary">重置变换</button>
        <button @click="saveAlignmentMarkers" class="btn-primary">保存对齐标记</button>
      </div>
    </div>

    <!-- 批量操作面板 -->
    <div class="batch-operation-panel">
      <h3>批量操作</h3>
      <button @click="alignAllImages" :disabled="isProcessing" class="btn-primary">
        {{ isProcessing ? '对齐中...' : '批量对齐所有图片' }}
      </button>
      <button @click="exportAlignedImages" :disabled="isProcessing || displayedImages.length === 0" class="btn-secondary">
        导出对齐结果
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted, nextTick } from 'vue';

// 基本配置
const alignConfig = reactive({
  timeSyncMode: 'real-time',
  spatialCoordinateSystem: 'relative',
  enableRwkvAnalysis: false,
  alignmentPrecision: 0.1
});

// 基本数据
const isProcessing = ref(false);
const transformerImages = reactive([
  { id: '1', name: 'A相红外图', type: 'phase-a', path: 'G:/JinKan_project/RWKV_Project/demo_pic/1.jpg' },
  { id: '2', name: 'B相红外图', type: 'phase-b', path: 'G:/JinKan_project/RWKV_Project/demo_pic/2.jpg' },
  { id: '3', name: 'C相红外图', type: 'phase-c', path: 'G:/JinKan_project/RWKV_Project/demo_pic/3.jpg' },
  { id: '4', name: '整体红外图', type: 'overall', path: 'G:/JinKan_project/RWKV_Project/demo_pic/6.jpeg' },
  { id: '5', name: '套管红外图', type: 'bushing', path: 'G:/JinKan_project/RWKV_Project/demo_pic/7.jpg' }
]);

// 时间轴相关
const timePoints = ref(['00:00:00', '00:01:00', '00:02:00', '00:03:00', '00:04:00', '00:05:00']);
const currentTimeIndex = ref(0);
const currentTimePoints = reactive<Record<string, string>>({});

// 图片显示相关
const selectedImage = ref<any>(null);
const showSpatialControl = ref(false);
const showAlignmentMarkers = ref(true);

// 图片状态
const imageLoading = reactive<Record<string, boolean>>({});
const imageErrors = reactive<Record<string, boolean>>({});
const imageDimensions = reactive<Record<string, {width: number, height: number}>>({});

// 图片变换参数
const imageZoom = ref(1);
const imageOpacity = ref(1);
const imageRotation = ref(0);

// 空间标记点
const imageMarkers = reactive<Record<string, Array<{x: number, y: number, color: string, label: string}>>>({});

// 计算属性
const displayedImages = computed(() => {
  // 根据当前时间点过滤要显示的图片
  // 这里简化处理，实际应该根据时间戳或索引进行过滤
  return transformerImages;
});

// 基本函数
const resetConfig = () => {
  Object.assign(alignConfig, {
    timeSyncMode: 'real-time',
    spatialCoordinateSystem: 'relative',
    enableRwkvAnalysis: false,
    alignmentPrecision: 0.1
  });
  resetImageTransform();
};

const applyConfig = () => {
  isProcessing.value = true;
  
  // 模拟处理过程
  setTimeout(() => {
    isProcessing.value = false;
    
    // 应用配置后，为每个图片生成对应的时间点
    transformerImages.forEach(image => {
      currentTimePoints[image.id] = timePoints.value[currentTimeIndex.value];
    });
  }, 1000);
};

// 时间控制函数
const onTimeChange = () => {
  // 更新所有图片的当前时间点
  transformerImages.forEach(image => {
    currentTimePoints[image.id] = timePoints.value[currentTimeIndex.value];
  });
  
  // 如果是实时同步模式，自动处理对齐
  if (alignConfig.timeSyncMode === 'real-time') {
    processTimeAlignment();
  }
};

const increaseTime = () => {
  if (currentTimeIndex.value < timePoints.value.length - 1) {
    currentTimeIndex.value++;
    onTimeChange();
  }
};

const decreaseTime = () => {
  if (currentTimeIndex.value > 0) {
    currentTimeIndex.value--;
    onTimeChange();
  }
};

// 图片处理函数
const getImageUrl = (path: string) => {
  // 处理图片路径，转换为可访问的URL
  // 在实际项目中，可能需要将本地路径转换为API端点或相对路径
  // 这里为了演示，直接使用原始路径
  return path;
};

const onImageLoad = (imageId: string) => {
  imageLoading[imageId] = false;
  imageErrors[imageId] = false;
};

const onImageError = (imageId: string) => {
  imageLoading[imageId] = false;
  imageErrors[imageId] = true;
};

const selectImage = (image: any) => {
  selectedImage.value = image;
  showSpatialControl.value = true;
  
  // 初始化标记点（如果不存在）
  if (!imageMarkers[image.id]) {
    imageMarkers[image.id] = generateDefaultMarkers(image.type);
  }
};

// 生成默认标记点
const generateDefaultMarkers = (type: string): Array<{x: number, y: number, color: string, label: string}> => {
  // 根据图片类型生成默认的空间标记点
  const defaultMarkers = [];
  
  switch (type) {
    case 'phase-a':
      defaultMarkers.push(
        { x: 30, y: 40, color: '#FF0000', label: 'A相关键点1' },
        { x: 50, y: 60, color: '#FF3333', label: 'A相关键点2' }
      );
      break;
    case 'phase-b':
      defaultMarkers.push(
        { x: 30, y: 40, color: '#00FF00', label: 'B相关键点1' },
        { x: 50, y: 60, color: '#33FF33', label: 'B相关键点2' }
      );
      break;
    case 'phase-c':
      defaultMarkers.push(
        { x: 30, y: 40, color: '#0000FF', label: 'C相关键点1' },
        { x: 50, y: 60, color: '#3333FF', label: 'C相关键点2' }
      );
      break;
    case 'overall':
      defaultMarkers.push(
        { x: 25, y: 30, color: '#FF0000', label: 'A相区域' },
        { x: 50, y: 30, color: '#00FF00', label: 'B相区域' },
        { x: 75, y: 30, color: '#0000FF', label: 'C相区域' },
        { x: 50, y: 70, color: '#FFFF00', label: '中心点' }
      );
      break;
    case 'bushing':
      defaultMarkers.push(
        { x: 25, y: 40, color: '#FF6600', label: '套管连接点1' },
        { x: 75, y: 40, color: '#FF6600', label: '套管连接点2' },
        { x: 50, y: 80, color: '#FF6600', label: '套管底部' }
      );
      break;
    default:
      defaultMarkers.push(
        { x: 50, y: 50, color: '#FFFFFF', label: '默认参考点' }
      );
  }
  
  return defaultMarkers;
};

// 空间变换控制
const resetImageTransform = () => {
  imageZoom.value = 1;
  imageOpacity.value = 1;
  imageRotation.value = 0;
};

const saveAlignmentMarkers = () => {
  if (!selectedImage.value) return;
  
  // 这里可以添加保存到服务器或本地存储的逻辑
  alert('对齐标记已保存');
};

// 批量操作函数
const alignAllImages = () => {
  if (isProcessing.value) return;
  
  isProcessing.value = true;
  
  // 模拟批量对齐过程
  setTimeout(() => {
    isProcessing.value = false;
    alert('所有图片对齐完成');
  }, 2000);
};

const exportAlignedImages = () => {
  // 这里可以添加导出逻辑
  alert('导出功能待实现');
};

// 时间对齐处理
const processTimeAlignment = () => {
  // 这里实现时间对齐的具体逻辑
};

// 获取类型标签
const getTypeLabel = (type: string): string => {
  const typeMap: Record<string, string> = {
    'phase-a': 'A相',
    'phase-b': 'B相',
    'phase-c': 'C相',
    'overall': '整体',
    'bushing': '套管'
  };
  return typeMap[type] || '未知';
};

// 生命周期
onMounted(async () => {
  resetConfig();
  
  // 初始化图片加载状态
  transformerImages.forEach(image => {
    imageLoading[image.id] = true;
  });
  
  // 初始时间点设置
  await nextTick();
  onTimeChange();
});

// 监听配置变化
watch(() => alignConfig.timeSyncMode, (newMode) => {
  if (newMode === 'real-time') {
    processTimeAlignment();
  }
});
</script>

<style scoped>
.spatial-temporal-alignment {
  padding: 20px;
  background-color: #f5f5f5;
  min-height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

/* 控制面板样式 */
.control-panel {
  background-color: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.config-section h3 {
  margin-top: 0;
  color: #333;
  font-size: 18px;
  margin-bottom: 15px;
}

.config-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
  gap: 10px;
}

.config-item label {
  flex: 0 0 120px;
  font-weight: 500;
  color: #555;
}

.config-item select,
.config-item input[type="range"] {
  flex: 1;
  padding: 5px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.config-item input[type="checkbox"] {
  margin-right: 5px;
}

.config-buttons {
  display: flex;
  gap: 10px;
  margin-top: 15px;
}

/* 时间轴样式 */
.timeline-section {
  background-color: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.timeline-section h3 {
  margin-top: 0;
  color: #333;
  font-size: 18px;
  margin-bottom: 15px;
}

.timeline-controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-icon {
  background: none;
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 8px 12px;
  cursor: pointer;
  font-size: 16px;
}

.btn-icon:hover {
  background-color: #f0f0f0;
}

.time-display {
  min-width: 80px;
  text-align: center;
  font-family: monospace;
  background-color: #f5f5f5;
  padding: 5px 10px;
  border-radius: 4px;
}

/* 图片显示区域样式 */
.image-display-container {
  background-color: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.image-display-container h3 {
  margin-top: 0;
  color: #333;
  font-size: 18px;
  margin-bottom: 15px;
}

.image-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.image-card {
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
  cursor: pointer;
  position: relative;
}

.image-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.image-card.selected {
  border-color: #409EFF;
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
}

.image-header {
  padding: 10px;
  background-color: #f8f8f8;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.image-header h4 {
  margin: 0;
  font-size: 14px;
  color: #333;
}

.image-type {
  background-color: #409EFF;
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
}

.image-wrapper {
  position: relative;
  padding-bottom: 75%; /* 4:3 Aspect Ratio */
  background-color: #f0f0f0;
  overflow: hidden;
}

.display-image {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
  transition: transform 0.3s, opacity 0.3s;
}

.image-loader,
.image-error {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  padding: 10px;
  border-radius: 4px;
  font-size: 14px;
}

.image-loader {
  background-color: rgba(255, 255, 255, 0.8);
  color: #666;
}

.image-error {
  background-color: rgba(255, 68, 68, 0.8);
  color: white;
}

.image-info {
  padding: 10px;
  background-color: #f8f8f8;
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #666;
}

/* 对齐标记样式 */
.alignment-markers {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.marker {
  position: absolute;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  transform: translate(-50%, -50%);
  box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.8);
}

/* 空间控制面板样式 */
.spatial-control-panel {
  background-color: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.spatial-control-panel h3 {
  margin-top: 0;
  color: #333;
  font-size: 18px;
  margin-bottom: 15px;
}

.spatial-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  align-items: center;
}

.control-group {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  min-width: 200px;
}

.control-group label {
  flex: 0 0 80px;
  font-weight: 500;
  color: #555;
}

.control-group input[type="range"] {
  flex: 1;
}

/* 批量操作面板样式 */
.batch-operation-panel {
  background-color: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.batch-operation-panel h3 {
  margin-top: 0;
  color: #333;
  font-size: 18px;
  margin-bottom: 15px;
}

.batch-operation-panel button {
  margin-right: 10px;
  margin-bottom: 10px;
}

/* 通用按钮样式 */
.btn-primary {
  background-color: #409EFF;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 8px 16px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.2s;
}

.btn-primary:hover:not(:disabled) {
  background-color: #66b1ff;
}

.btn-primary:disabled {
  background-color: #a0cfff;
  cursor: not-allowed;
}

.btn-secondary {
  background-color: #67c23a;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 8px 16px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.2s;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #85ce61;
}

.btn-secondary:disabled {
  background-color: #b3e19d;
  cursor: not-allowed;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .config-item {
    flex-direction: column;
    align-items: stretch;
  }
  
  .config-item label {
    flex: none;
  }
  
  .image-grid {
    grid-template-columns: 1fr;
  }
  
  .spatial-controls {
    flex-direction: column;
    align-items: stretch;
  }
  
  .control-group {
    flex: none;
  }
}
</style>