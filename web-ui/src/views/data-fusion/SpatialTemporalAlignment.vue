<template>
  <div class="time-series-alignment">
    <!-- 子模块导航 -->
    <div class="submodule-navigation">
      <el-card shadow="hover">
        <div class="nav-buttons">
          <el-button type="primary" plain>时空对齐主模块</el-button>
          <el-button type="success" @click="navigateToMonitoring">实时融合数据监测</el-button>
        </div>
      </el-card>
    </div>
    <!-- 时间序列对齐配置 -->
    <el-card>
      <template #header>
        <div class="card-header">
          <span>时间序列对齐配置</span>
        </div>
      </template>
      
      <el-form :model="timeAlignConfig" label-width="120px">
        <el-form-item label="对齐时间范围">
          <el-date-picker
            v-model="timeAlignConfig.timeRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="时间精度">
          <el-select v-model="timeAlignConfig.timePrecision" style="width: 100%">
            <el-option label="毫秒" value="millisecond"></el-option>
            <el-option label="秒" value="second"></el-option>
            <el-option label="分钟" value="minute"></el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item label="对齐算法">
          <el-select v-model="timeAlignConfig.alignmentAlgorithm" style="width: 100%">
            <el-option label="最近时间匹配" value="nearest"></el-option>
            <el-option label="线性插值" value="linear"></el-option>
            <el-option label="样条插值" value="spline"></el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="alignData" :loading="isProcessing">执行对齐</el-button>
          <el-button @click="resetTimeConfig">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <!-- 图片序列选择 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>图片序列选择</span>
          <el-button type="primary" @click="loadImageSequences" :loading="isLoading" style="float: right;">
            加载图片序列
          </el-button>
        </div>
      </template>
      
      <div class="sequence-selector">
        <el-button 
          v-for="sequence in imageSequences" 
          :key="sequence.id" 
          @click="selectSequence(sequence.id)" 
          :type="selectedSequenceId === sequence.id ? 'primary' : 'default'"
          class="sequence-button"
        >
          {{ sequence.name }}
        </el-button>
      </div>
    </el-card>
    
    <!-- 图片对比展示区域 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>可见光与红外图片对比</span>
          <span v-if="currentSequence">{{ currentSequence.name }}</span>
          <div class="time-info" v-if="currentTimePoint">
            时间: {{ formatDateTime(currentTimePoint.timestamp) }}
          </div>
        </div>
      </template>
      
      <div class="comparison-container">
        <!-- 加载状态 -->
        <div v-if="isLoading" class="loading-container">
          <div class="loading-spinner"></div>
          <p>图片加载中...</p>
        </div>
        
        <!-- 错误状态 -->
        <div v-else-if="loadError" class="error-container">
          <div class="error-icon">!</div>
          <p>{{ loadError }}</p>
          <el-button type="primary" @click="retryLoad">重试加载</el-button>
        </div>
        
        <!-- 图片对比显示 -->
        <div v-else-if="currentImages" class="image-comparison">
          <div class="image-wrapper">
            <div class="image-title">可见光图片</div>
            <img 
              :src="currentImages.visible.path" 
              :alt="currentImages.visible.name"
              class="display-image"
              @error="handleImageError('visible')"
            />
            <div class="image-metadata">
              <span>拍摄时间: {{ formatDateTime(currentImages.visible.timestamp) }}</span>
              <span v-if="currentImages.visible.temperature">温度: {{ currentImages.visible.temperature }}°C</span>
            </div>
          </div>
          
          <div class="image-wrapper">
            <div class="image-title">红外图片</div>
            <img 
              :src="currentImages.infrared.path" 
              :alt="currentImages.infrared.name"
              class="display-image"
              @error="handleImageError('infrared')"
            />
            <div class="image-metadata">
              <span>拍摄时间: {{ formatDateTime(currentImages.infrared.timestamp) }}</span>
              <span v-if="currentImages.infrared.temperature">温度: {{ currentImages.infrared.temperature }}°C</span>
            </div>
          </div>
        </div>
        
        <!-- 未选择序列 -->
        <div v-else class="no-sequence-container">
          <p>请从上方选择一个图片序列</p>
        </div>
      </div>
    </el-card>
    
    <!-- 时间轴控制 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>时间轴控制</span>
        </div>
      </template>
      
      <div class="timeline-control">
        <el-slider
          v-model="currentTimeIndex"
          :min="0"
          :max="currentSequence ? currentSequence.timePoints.length - 1 : 0"
          :step="1"
          :marks="generateTimeMarks()"
          @change="updateCurrentTime"
        />
        
        <div class="timeline-controls">
          <el-button @click="goToFirst" :disabled="currentTimeIndex <= 0">
            <el-icon><ArrowLeftBold /></el-icon>
          </el-button>
          <el-button @click="goToPrevious" :disabled="currentTimeIndex <= 0">
            <el-icon><ArrowLeft /></el-icon>
          </el-button>
          <el-button @click="playPause" :type="isPlaying ? 'danger' : 'primary'">
            <el-icon v-if="isPlaying"><VideoPause /></el-icon>
            <el-icon v-else><VideoPlay /></el-icon>
          </el-button>
          <el-button @click="goToNext" :disabled="currentSequence && currentTimeIndex >= currentSequence.timePoints.length - 1">
            <el-icon><ArrowRight /></el-icon>
          </el-button>
          <el-button @click="goToLast" :disabled="currentSequence && currentTimeIndex >= currentSequence.timePoints.length - 1">
            <el-icon><ArrowRightBold /></el-icon>
          </el-button>
          
          <el-input-number 
            v-model="playbackSpeed" 
            :min="0.1" 
            :max="5" 
            :step="0.1"
            style="width: 100px; margin-left: 20px;"
            placeholder="播放速度"
          />
        </div>
      </div>
    </el-card>
    
    <!-- 传感器数据展示 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>传感器数据展示</span>
        </div>
      </template>
      
      <div class="sensor-data-container">
        <div v-if="isLoading" class="loading-container">
          <div class="loading-spinner"></div>
          <p>加载传感器数据中...</p>
        </div>
        
        <div v-else-if="currentSensorData" class="sensor-data">
          <el-table :data="currentSensorData" style="width: 100%">
            <el-table-column prop="name" label="传感器名称" width="120"></el-table-column>
            <el-table-column prop="value" label="数值" width="100"></el-table-column>
            <el-table-column prop="unit" label="单位" width="80"></el-table-column>
            <el-table-column prop="timestamp" label="时间" :formatter="formatDateTime"></el-table-column>
            <el-table-column prop="status" label="状态" width="80">
              <template #default="scope">
                <el-tag :type="scope.row.status === 'normal' ? 'success' : 'danger'">
                  {{ scope.row.status === 'normal' ? '正常' : '异常' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <div v-else class="no-data-container">
          <p>暂无传感器数据</p>
        </div>
      </div>
    </el-card>
    
    <!-- 对齐结果可视化 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>时间序列对齐结果</span>
        </div>
      </template>
      
      <div class="alignment-result">
        <div v-if="alignmentResult" class="result-chart">
          <!-- 这里可以集成图表库展示对齐结果 -->
          <div class="chart-placeholder">
            <p>时间序列对齐结果可视化区域</p>
            <div class="alignment-stats">
              <el-descriptions :column="2" border>
                <el-descriptions-item label="对齐时间点数量">{{ alignmentResult.totalPoints }}</el-descriptions-item>
                <el-descriptions-item label="平均误差">{{ alignmentResult.avgError.toFixed(2) }}ms</el-descriptions-item>
                <el-descriptions-item label="最大误差">{{ alignmentResult.maxError.toFixed(2) }}ms</el-descriptions-item>
                <el-descriptions-item label="对齐完成时间">{{ formatDateTime(alignmentResult.completedAt) }}</el-descriptions-item>
              </el-descriptions>
            </div>
          </div>
        </div>
        
        <div v-else class="no-result-container">
          <p>请点击"执行对齐"按钮生成对齐结果</p>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue';
import { ElMessage } from 'element-plus';
import { ArrowLeft, ArrowRight, ArrowLeftBold, ArrowRightBold, VideoPlay, VideoPause } from '@element-plus/icons-vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// 类型定义
interface TimePoint {
  id: string;
  timestamp: number;
  visibleImageId: string;
  infraredImageId: string;
}

interface ImageData {
  id: string;
  path: string;
  name: string;
  timestamp: number;
  temperature?: number;
  type: 'visible' | 'infrared';
  loaded?: boolean;
  error?: boolean;
}

interface ImagePair {
  visible: ImageData;
  infrared: ImageData;
}

interface ImageSequence {
  id: string;
  name: string;
  location: string;
  timePoints: TimePoint[];
  images: {
    visible: ImageData[];
    infrared: ImageData[];
  };
}

interface SensorDataPoint {
  id: string;
  name: string;
  value: number;
  unit: string;
  timestamp: number;
  status: 'normal' | 'abnormal';
}

interface AlignmentResult {
  totalPoints: number;
  alignedPoints: number;
  avgError: number;
  maxError: number;
  completedAt: number;
  data: Array<{
    timestamp: number;
    imagePair: ImagePair;
    sensorData: SensorDataPoint[];
    error: number;
  }>;
}

interface TimeAlignConfig {
  timeRange: [Date, Date] | null;
  timePrecision: 'millisecond' | 'second' | 'minute';
  alignmentAlgorithm: 'nearest' | 'linear' | 'spline';
}

// 时间对齐配置
const timeAlignConfig = reactive<TimeAlignConfig>({
  timeRange: null,
  timePrecision: 'second',
  alignmentAlgorithm: 'nearest'
});

// 状态管理
const isLoading = ref(false);
const isProcessing = ref(false);
const loadError = ref<string>('');
const selectedSequenceId = ref<string>('');
const currentTimeIndex = ref(0);
const isPlaying = ref(false);
const playbackSpeed = ref(1.0);
const playInterval = ref<number | null>(null);

// 图片序列数据
const imageSequences = ref<ImageSequence[]>([]);
const currentSequence = computed(() => 
  imageSequences.value.find(seq => seq.id === selectedSequenceId.value)
);

const currentTimePoint = computed(() => {
  if (!currentSequence.value || currentSequence.value.timePoints.length === 0) return null;
  return currentSequence.value.timePoints[currentTimeIndex.value];
});

const currentImages = computed<ImagePair | null>(() => {
  if (!currentTimePoint.value || !currentSequence.value) return null;
  
  const visible = currentSequence.value.images.visible.find(
    img => img.id === currentTimePoint.value.visibleImageId
  );
  
  const infrared = currentSequence.value.images.infrared.find(
    img => img.id === currentTimePoint.value.infraredImageId
  );
  
  if (!visible || !infrared) return null;
  
  return { visible, infrared };
});

// 传感器数据
const currentSensorData = ref<SensorDataPoint[]>([]);

// 对齐结果
const alignmentResult = ref<AlignmentResult | null>(null);

// 初始化默认时间范围（最近24小时）
const initDefaultTimeRange = () => {
  const end = new Date();
  const start = new Date();
  start.setHours(start.getHours() - 24);
  timeAlignConfig.timeRange = [start, end];
};

// 生成模拟图片序列数据
const generateMockImageSequences = (): ImageSequence[] => {
  const baseTime = Date.now() - 24 * 60 * 60 * 1000; // 24小时前
  const sequences: ImageSequence[] = [];
  const locations = ['A相变压器', 'B相变压器', 'C相变压器', '整体变压器', '变压器套管'];
  
  locations.forEach((location, index) => {
    const timePoints: TimePoint[] = [];
    const visibleImages: ImageData[] = [];
    const infraredImages: ImageData[] = [];
    
    // 为每个位置生成10个时间点
    for (let i = 0; i < 10; i++) {
      const timestamp = baseTime + i * 2 * 60 * 60 * 1000; // 每2小时一个点
      const visibleTemp = 25 + Math.random() * 5;
      const infraredTemp = 65 + Math.random() * 10;
      
      // 生成可见光图片
      const visibleId = `${location}-visible-${i}`;
      visibleImages.push({
        id: visibleId,
        path: `/demo_pic/${location.replace(/相|整体|变压器|套管/g, '')}_visible_${i}.jpg`,
        name: `${location}可见光图`,
        timestamp,
        temperature: Math.round(visibleTemp * 10) / 10,
        type: 'visible',
        loaded: false
      });
      
      // 生成红外图片
      const infraredId = `${location}-infrared-${i}`;
      infraredImages.push({
        id: infraredId,
        path: `/demo_pic/${location.replace(/相|整体|变压器|套管/g, '')}_infrared_${i}.jpg`,
        name: `${location}红外图`,
        timestamp,
        temperature: Math.round(infraredTemp * 10) / 10,
        type: 'infrared',
        loaded: false
      });
      
      // 添加时间点
      timePoints.push({
        id: `${location}-time-${i}`,
        timestamp,
        visibleImageId: visibleId,
        infraredImageId: infraredId
      });
    }
    
    sequences.push({
      id: `sequence-${index + 1}`,
      name: location,
      location,
      timePoints,
      images: {
        visible: visibleImages,
        infrared: infraredImages
      }
    });
  });
  
  return sequences;
};

// 生成模拟传感器数据
const generateMockSensorData = (timestamp: number): SensorDataPoint[] => {
  const sensors = [
    { name: '温度传感器1', unit: '°C', min: 20, max: 30, normalRange: [20, 30] },
    { name: '温度传感器2', unit: '°C', min: 60, max: 80, normalRange: [60, 80] },
    { name: '电流传感器', unit: 'A', min: 50, max: 100, normalRange: [50, 90] },
    { name: '电压传感器', unit: 'V', min: 380, max: 420, normalRange: [380, 415] },
    { name: '振动传感器', unit: 'mm/s', min: 0.1, max: 5, normalRange: [0.1, 3] }
  ];
  
  return sensors.map((sensor, index) => {
    const value = sensor.min + Math.random() * (sensor.max - sensor.min);
    const status = value >= sensor.normalRange[0] && value <= sensor.normalRange[1] ? 'normal' : 'abnormal';
    
    return {
      id: `sensor-${index + 1}`,
      name: sensor.name,
      value: Math.round(value * 10) / 10,
      unit: sensor.unit,
      timestamp: timestamp + Math.floor(Math.random() * 1000), // 添加一些时间偏移
      status
    };
  });
};

// 加载图片序列
const loadImageSequences = async () => {
  isLoading.value = true;
  loadError.value = '';
  
  try {
    // 模拟API调用延迟
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // 使用模拟数据
    imageSequences.value = generateMockImageSequences();
    
    // 默认选择第一个序列
    if (imageSequences.value.length > 0 && !selectedSequenceId.value) {
      selectedSequenceId.value = imageSequences.value[0].id;
    }
    
    ElMessage.success('图片序列加载成功');
  } catch (error) {
    loadError.value = '图片序列加载失败';
    ElMessage.error('图片序列加载失败');
  } finally {
    isLoading.value = false;
  }
};

// 选择图片序列
const selectSequence = (sequenceId: string) => {
  selectedSequenceId.value = sequenceId;
  currentTimeIndex.value = 0;
  updateCurrentTime();
};

// 更新当前时间点的传感器数据
const updateCurrentTime = () => {
  if (currentTimePoint.value) {
    currentSensorData.value = generateMockSensorData(currentTimePoint.value.timestamp);
  }
};

// 时间轴控制方法
const goToFirst = () => {
  currentTimeIndex.value = 0;
  updateCurrentTime();
};

const goToPrevious = () => {
  if (currentTimeIndex.value > 0) {
    currentTimeIndex.value--;
    updateCurrentTime();
  }
};

const goToNext = () => {
  if (currentSequence.value && currentTimeIndex.value < currentSequence.value.timePoints.length - 1) {
    currentTimeIndex.value++;
    updateCurrentTime();
  }
};

const goToLast = () => {
  if (currentSequence.value) {
    currentTimeIndex.value = currentSequence.value.timePoints.length - 1;
    updateCurrentTime();
  }
};

const playPause = () => {
  if (!currentSequence.value || currentSequence.value.timePoints.length <= 1) {
    ElMessage.warning('没有足够的时间点进行播放');
    return;
  }
  
  if (isPlaying.value) {
    // 暂停播放
    if (playInterval.value !== null) {
      clearInterval(playInterval.value);
      playInterval.value = null;
    }
  } else {
    // 开始播放
    const interval = 1000 / playbackSpeed.value;
    playInterval.value = window.setInterval(() => {
      if (currentSequence.value && currentTimeIndex.value < currentSequence.value.timePoints.length - 1) {
        currentTimeIndex.value++;
        updateCurrentTime();
      } else {
        // 播放结束
        playPause();
      }
    }, interval);
  }
  
  isPlaying.value = !isPlaying.value;
};

// 生成时间轴标记
const generateTimeMarks = () => {
  const marks: Record<number, string> = {};
  if (!currentSequence.value || currentSequence.value.timePoints.length === 0) {
    return marks;
  }
  
  // 最多显示5个标记
  const totalPoints = currentSequence.value.timePoints.length;
  const step = totalPoints > 5 ? Math.floor(totalPoints / 5) : 1;
  
  for (let i = 0; i < totalPoints; i += step) {
    const point = currentSequence.value!.timePoints[i];
    const date = new Date(point.timestamp);
    marks[i] = `${date.getHours()}:${date.getMinutes().toString().padStart(2, '0')}`;
  }
  
  // 确保最后一个点有标记
  if (totalPoints > 0) {
    const lastPoint = currentSequence.value!.timePoints[totalPoints - 1];
    const date = new Date(lastPoint.timestamp);
    marks[totalPoints - 1] = `${date.getHours()}:${date.getMinutes().toString().padStart(2, '0')}`;
  }
  
  return marks;
};

// 执行时间序列对齐
const alignData = async () => {
  if (!currentSequence.value) {
    ElMessage.warning('请先选择一个图片序列');
    return;
  }
  
  isProcessing.value = true;
  
  try {
    // 模拟对齐算法执行
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    const alignedData = currentSequence.value.timePoints.map(point => {
      const sensorData = generateMockSensorData(point.timestamp);
      const visibleImg = currentSequence.value!.images.visible.find(img => img.id === point.visibleImageId);
      const infraredImg = currentSequence.value!.images.infrared.find(img => img.id === point.infraredImageId);
      const error = Math.random() * 50; // 模拟时间误差
      
      return {
        timestamp: point.timestamp,
        imagePair: {
          visible: visibleImg!,
          infrared: infraredImg!
        },
        sensorData,
        error
      };
    });
    
    // 计算对齐统计信息
    const totalError = alignedData.reduce((sum, item) => sum + item.error, 0);
    const maxError = Math.max(...alignedData.map(item => item.error));
    
    alignmentResult.value = {
      totalPoints: alignedData.length,
      alignedPoints: alignedData.length,
      avgError: totalError / alignedData.length,
      maxError,
      completedAt: Date.now(),
      data: alignedData
    };
    
    ElMessage.success('时间序列对齐完成');
  } catch (error) {
    ElMessage.error('时间序列对齐失败');
  } finally {
    isProcessing.value = false;
  }
};

// 重置时间配置
const resetTimeConfig = () => {
  initDefaultTimeRange();
  timeAlignConfig.timePrecision = 'second';
  timeAlignConfig.alignmentAlgorithm = 'nearest';
  ElMessage.success('配置已重置');
};

// 重试加载
const retryLoad = () => {
  loadError.value = '';
  loadImageSequences();
};

// 处理图片加载错误
const handleImageError = (type: 'visible' | 'infrared') => {
  ElMessage.warning(`${type === 'visible' ? '可见光' : '红外'}图片加载失败，将使用备用图片`);
};

// 导航到实时融合数据监测模块
const navigateToMonitoring = () => {
  router.push('/data-fusion/spatial-temporal/real-time-monitoring');
};

// 格式化日期时间
const formatDateTime = (timestamp: number): string => {
  const date = new Date(timestamp);
  return `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')} ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}:${date.getSeconds().toString().padStart(2, '0')}`;
};

// 生命周期钩子
onMounted(() => {
  initDefaultTimeRange();
  loadImageSequences();
});

onUnmounted(() => {
  // 清理定时器
  if (playInterval.value !== null) {
    clearInterval(playInterval.value);
  }
});
</script>

<style scoped>
.time-series-alignment {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.submodule-navigation {
  margin-bottom: 20px;
}

.nav-buttons {
  display: flex;
  gap: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
  flex-wrap: wrap;
  gap: 10px;
}

.time-info {
  font-size: 14px;
  color: #606266;
  font-weight: normal;
}

.sequence-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 10px;
}

.sequence-button {
  min-width: 120px;
}

/* 图片对比区域样式 */
.comparison-container {
  min-height: 500px;
  background-color: #f0f2f5;
  border-radius: 8px;
  padding: 20px;
}

.image-comparison {
  display: flex;
  gap: 20px;
  justify-content: space-around;
  align-items: flex-start;
}

.image-wrapper {
  flex: 1;
  max-width: 48%;
}

.image-title {
  text-align: center;
  font-weight: bold;
  margin-bottom: 10px;
  color: #303133;
}

.display-image {
  width: 100%;
  height: auto;
  max-height: 400px;
  object-fit: contain;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  background-color: #ffffff;
}

.image-metadata {
  margin-top: 10px;
  padding: 10px;
  background-color: #ffffff;
  border-radius: 4px;
  font-size: 14px;
  color: #606266;
}

.image-metadata span {
  margin-right: 15px;
}

/* 加载和错误状态样式 */
.loading-container, .error-container, .no-sequence-container, .no-data-container, .no-result-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 40px;
  min-height: 300px;
}

.loading-container p, .error-container p, .no-sequence-container p, .no-data-container p, .no-result-container p {
  margin-top: 16px;
  color: #606266;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #409eff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error-icon {
  width: 48px;
  height: 48px;
  background-color: #f56c6c;
  color: white;
  font-size: 32px;
  font-weight: bold;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 时间轴控制样式 */
.timeline-control {
  padding: 20px 0;
}

.timeline-controls {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-top: 20px;
}

.timeline-controls .el-button {
  width: 40px;
  height: 40px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 传感器数据样式 */
.sensor-data-container {
  padding: 10px 0;
}

/* 对齐结果样式 */
.alignment-result {
  padding: 20px 0;
}

.chart-placeholder {
  height: 300px;
  background-color: #ffffff;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.alignment-stats {
  margin-top: 20px;
  width: 100%;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .time-series-alignment {
    padding: 10px;
  }
  
  .image-comparison {
    flex-direction: column;
  }
  
  .image-wrapper {
    max-width: 100%;
  }
  
  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .card-header .el-button {
    width: 100%;
  }
  
  .timeline-controls {
    flex-wrap: wrap;
  }
}
</style>