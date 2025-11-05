<template>
  <div class="image-generation-container">
    <el-card shadow="hover" class="main-card">
      <template #header>
        <div class="header-content">
          <h2>变压器图像AI生成系统</h2>
          <div class="header-actions">
            <el-button type="primary" @click="generateImages" :loading="isGenerating">
              <el-icon><Refresh /></el-icon> 生成图像
            </el-button>
            <el-button type="success" @click="saveImages" :disabled="!generatedImagesVisible">
              <el-icon><Download /></el-icon> 保存图像
            </el-button>
          </div>
        </div>
      </template>

      <!-- 配置区域 -->
      <el-card shadow="hover" class="config-card">
        <template #header>
          <div class="config-header">图像生成参数设置</div>
        </template>
        
        <el-form :model="generationConfig" label-width="120px" size="default">
          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="变压器类型">
                <el-select v-model="generationConfig.transformer_type" placeholder="请选择变压器类型">
                  <el-option label="油浸式变压器" value="oil-immersed"></el-option>
                  <el-option label="干式变压器" value="dry-type"></el-option>
                </el-select>
              </el-form-item>
            </el-col>
            
            <el-col :span="8">
              <el-form-item label="相位选择">
                <el-select v-model="generationConfig.phase" placeholder="请选择相位">
                  <el-option label="整体" value="overall"></el-option>
                  <el-option label="A相" value="A"></el-option>
                  <el-option label="B相" value="B"></el-option>
                  <el-option label="C相" value="C"></el-option>
                </el-select>
              </el-form-item>
            </el-col>
            
            <el-col :span="8">
              <el-form-item label="设备状态">
                <el-select v-model="generationConfig.condition" placeholder="请选择设备状态">
                  <el-option label="正常" value="normal"></el-option>
                  <el-option label="警告" value="warning"></el-option>
                  <el-option label="故障" value="error"></el-option>
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="8">
              <el-form-item label="图像类型">
                <el-checkbox-group v-model="generationConfig.image_type">
                  <el-checkbox label="visible">可见光图像</el-checkbox>
                  <el-checkbox label="infrared">红外图像</el-checkbox>
                </el-checkbox-group>
              </el-form-item>
            </el-col>
            
            <el-col :span="8">
              <el-form-item label="分辨率">
                <el-select v-model="generationConfig.resolution" placeholder="请选择分辨率">
                  <el-option label="600x400" value="600x400"></el-option>
                  <el-option label="800x600" value="800x600"></el-option>
                  <el-option label="1024x768" value="1024x768"></el-option>
                </el-select>
              </el-form-item>
            </el-col>
            
            <el-col :span="8">
              <el-form-item label="包含传感器数据">
                <el-switch v-model="generationConfig.include_sensor_data"></el-switch>
              </el-form-item>
            </el-col>
          </el-row>
        </el-form>
      </el-card>

      <!-- 图像展示区域 -->
      <div class="image-display-container">
        <!-- 可见光图像 -->
        <div v-if="generationConfig.image_type.includes('visible') && generatedImages.visible" class="image-item">
          <el-card shadow="hover" class="image-card">
            <template #header>
              <div class="image-header">
                <h3>可见光图像</h3>
                <div class="image-actions">
                  <el-button size="small" @click="zoomIn('visible')">
                    <el-icon><ZoomIn /></el-icon> 放大
                  </el-button>
                  <el-button size="small" @click="zoomOut('visible')">
                    <el-icon><ZoomOut /></el-icon> 缩小
                  </el-button>
                  <el-button size="small" @click="resetZoom('visible')">
                    <el-icon><Refresh /></el-icon> 重置
                  </el-button>
                </div>
              </div>
            </template>
            
            <div class="image-wrapper" :style="{ overflow: 'hidden' }">
              <img 
                :src="generatedImages.visible" 
                alt="变压器可见光图像" 
                class="generated-image" 
                :style="{
                  transform: `scale(${imageZoom.visible})`,
                  transition: 'transform 0.3s ease'
                }"
                @error="handleImageError('visible')"
              />
            </div>
          </el-card>
        </div>

        <!-- 红外图像 -->
        <div v-if="generationConfig.image_type.includes('infrared') && generatedImages.infrared" class="image-item">
          <el-card shadow="hover" class="image-card">
            <template #header>
              <div class="image-header">
                <h3>红外图像</h3>
                <div class="image-actions">
                  <el-button size="small" @click="zoomIn('infrared')">
                    <el-icon><ZoomIn /></el-icon> 放大
                  </el-button>
                  <el-button size="small" @click="zoomOut('infrared')">
                    <el-icon><ZoomOut /></el-icon> 缩小
                  </el-button>
                  <el-button size="small" @click="resetZoom('infrared')">
                    <el-icon><Refresh /></el-icon> 重置
                  </el-button>
                </div>
              </div>
            </template>
            
            <div class="image-wrapper" :style="{ overflow: 'hidden' }">
              <img 
                :src="generatedImages.infrared" 
                alt="变压器红外图像" 
                class="generated-image" 
                :style="{
                  transform: `scale(${imageZoom.infrared})`,
                  transition: 'transform 0.3s ease'
                }"
                @error="handleImageError('infrared')"
              />
            </div>
          </el-card>
        </div>
      </div>

      <!-- 对比视图 -->
      <el-card shadow="hover" class="comparison-card" v-if="generatedImagesVisible && generationConfig.image_type.length > 1">
        <template #header>
          <div class="comparison-header">图像对比视图</div>
        </template>
        
        <div class="comparison-wrapper">
          <div class="comparison-slider" ref="comparisonSlider">
            <div class="comparison-slider-handle" :style="{ left: `${sliderPosition}%` }" @mousedown="startDragging">
              <el-icon><ArrowLeftRight /></el-icon>
            </div>
            <div class="comparison-left" :style="{ width: `${sliderPosition}%` }">
              <img 
                :src="generatedImages.visible || generatedImages.infrared" 
                alt="左侧对比图像" 
                class="comparison-image"
              />
              <div class="comparison-label">左侧图像</div>
            </div>
            <div class="comparison-right" :style="{ width: `${100 - sliderPosition}%` }">
              <img 
                :src="generatedImages.infrared || generatedImages.visible" 
                alt="右侧对比图像" 
                class="comparison-image"
              />
              <div class="comparison-label">右侧图像</div>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 图像信息和传感器数据 -->
      <div v-if="imageInfo" class="info-container">
        <el-card shadow="hover" class="info-card">
          <template #header>
            <div class="info-header">图像信息</div>
          </template>
          
          <el-descriptions :column="2" border>
            <el-descriptions-item label="变压器类型">{{ imageInfo.transformer_type === 'oil-immersed' ? '油浸式变压器' : '干式变压器' }}</el-descriptions-item>
            <el-descriptions-item label="相位选择">{{ imageInfo.phase === 'overall' ? '整体' : imageInfo.phase + '相' }}</el-descriptions-item>
            <el-descriptions-item label="设备状态">
              <el-tag :type="getStatusType(imageInfo.condition)">
                {{ imageInfo.condition === 'normal' ? '正常' : imageInfo.condition === 'warning' ? '警告' : '故障' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="分辨率">{{ imageInfo.resolution }}</el-descriptions-item>
            <el-descriptions-item label="生成时间">{{ imageInfo.timestamp }}</el-descriptions-item>
            <el-descriptions-item label="处理时间">{{ processingTime }}ms</el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 传感器数据 -->
        <el-card shadow="hover" class="sensor-card" v-if="sensorData">
          <template #header>
            <div class="sensor-header">
              <h3>相关传感器数据</h3>
              <el-button type="primary" size="small" @click="refreshSensorData">
                <el-icon><Refresh /></el-icon> 刷新数据
              </el-button>
            </div>
          </template>
          
          <div class="sensor-data-tabs">
            <el-tabs v-model="activeSensorTab" type="card">
              <el-tab-pane label="温度数据" name="temperature">
                <div class="sensor-grid">
                  <div class="sensor-item" v-for="(item, index) in temperatureData" :key="index">
                    <div class="sensor-name">{{ item.name }}</div>
                    <div class="sensor-value" :class="{ 'abnormal': item.status === 'abnormal' }">
                      {{ item.value }}{{ item.unit }}
                    </div>
                    <div class="sensor-status">
                      <el-tag :type="item.status === 'normal' ? 'success' : 'danger'" size="small">
                        {{ item.status === 'normal' ? '正常' : '异常' }}
                      </el-tag>
                    </div>
                  </div>
                </div>
              </el-tab-pane>
              
              <el-tab-pane label="油相关数据" name="oil">
                <div class="sensor-grid">
                  <div class="sensor-item" v-for="(item, index) in oilData" :key="index">
                    <div class="sensor-name">{{ item.name || '油位' }}</div>
                    <div class="sensor-value" :class="{ 'abnormal': item.status === 'abnormal' }">
                      {{ item.value }}{{ item.unit }}
                    </div>
                    <div class="sensor-status">
                      <el-tag :type="item.status === 'normal' ? 'success' : 'danger'" size="small">
                        {{ item.status === 'normal' ? '正常' : '异常' }}
                      </el-tag>
                    </div>
                  </div>
                </div>
              </el-tab-pane>
            </el-tabs>
          </div>
        </el-card>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { Refresh, Download, ZoomIn, ZoomOut } from "@element-plus/icons-vue";

// 生成配置
const generationConfig = reactive({
  transformer_type: 'oil-immersed',
  phase: 'overall',
  image_type: ['visible', 'infrared'],
  include_sensor_data: true,
  resolution: '800x600',
  condition: 'normal'
});

// 状态管理
const isGenerating = ref(false);
const generatedImages = reactive({
  visible: '',
  infrared: ''
});
const imageZoom = reactive({
  visible: 1,
  infrared: 1
});
const imageInfo = ref<any>(null);
const sensorData = ref<any>(null);
const processingTime = ref(0);
const activeSensorTab = ref('temperature');
const sliderPosition = ref(50);
const isDragging = ref(false);
const comparisonSlider = ref<HTMLElement | null>(null);

// 计算属性
const generatedImagesVisible = computed(() => {
  return generatedImages.visible || generatedImages.infrared;
});

const temperatureData = computed(() => {
  if (!sensorData.value?.data) return [];
  
  const data = sensorData.value.data;
  const temps = [];
  
  if (data.winding_temperature) {
    temps.push({
      name: '绕组温度',
      value: data.winding_temperature.value,
      unit: data.winding_temperature.unit,
      status: data.winding_temperature.status
    });
  }
  
  if (data.core_temperature) {
    temps.push({
      name: '铁芯温度',
      value: data.core_temperature.value,
      unit: data.core_temperature.unit,
      status: data.core_temperature.status
    });
  }
  
  if (data.joint_temperature) {
    temps.push({
      name: '接头温度',
      value: data.joint_temperature.value,
      unit: data.joint_temperature.unit,
      status: data.joint_temperature.status
    });
  }
  
  if (data.environment?.temperature) {
    temps.push({
      name: '环境温度',
      value: data.environment.temperature.value,
      unit: data.environment.temperature.unit,
      status: data.environment.temperature.status
    });
  }
  
  return temps;
});

const oilData = computed(() => {
  if (!sensorData.value?.data) return [];
  
  const data = sensorData.value.data;
  const oils = [];
  
  if (data.oil_level) {
    oils.push({
      name: '油位',
      value: data.oil_level.value,
      unit: data.oil_level.unit,
      status: data.oil_level.status
    });
  }
  
  if (data.oil_temperature) {
    oils.push({
      name: '油温',
      value: data.oil_temperature.value,
      unit: data.oil_temperature.unit,
      status: data.oil_temperature.status
    });
  }
  
  if (data.oil_pressure) {
    oils.push({
      name: '油压',
      value: data.oil_pressure.value,
      unit: data.oil_pressure.unit,
      status: data.oil_pressure.status
    });
  }
  
  return oils;
});

// 方法
const generateImages = async () => {
  if (!generationConfig.image_type.length) {
    ElMessage.warning('请至少选择一种图像类型');
    return;
  }
  
  isGenerating.value = true;
  
  try {
    // 模拟API调用延迟
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    // 使用模拟数据，确保即使没有后端也能正常显示
    const mockResult = {
      ok: true,
      images: {},
      image_info: {
        transformer_type: generationConfig.transformer_type === 'oil-immersed' ? '油浸式变压器' : '干式变压器',
        phase: generationConfig.phase === 'overall' ? '整体' : `${generationConfig.phase}相`,
        condition: generationConfig.condition === 'normal' ? '正常' : generationConfig.condition === 'warning' ? '警告' : '故障',
        timestamp: new Date().toLocaleString('zh-CN')
      },
      processing_time: 2.5,
      sensor_data: {
        temperature: Math.round((Math.random() * 10 + 60) * 10) / 10,
        pressure: Math.round((Math.random() * 5 + 10) * 10) / 10,
        vibration: Math.round((Math.random() * 2 + 1) * 10) / 10,
        sound_level: Math.round(Math.random() * 30 + 60)
      }
    };
    
    // 使用占位图服务，确保在没有实际图片文件的情况下也能正常显示
    if (generationConfig.image_type.includes('visible')) {
      // 根据设备状态生成不同颜色的占位图
      const color = generationConfig.condition === 'normal' ? '4CAF50' : generationConfig.condition === 'warning' ? 'FF9800' : 'F44336';
      mockResult.images.visible = `https://via.placeholder.com/800x600/${color}/FFFFFF?text=变压器_${generationConfig.condition === 'normal' ? '正常' : generationConfig.condition === 'warning' ? '警告' : '故障'}_${generationConfig.phase === 'overall' ? '整体' : generationConfig.phase + '相'}`;
    }
    
    if (generationConfig.image_type.includes('infrared')) {
      // 红外图像使用红黄色调
      mockResult.images.infrared = 'https://via.placeholder.com/800x600/FF5722/Ffffff?text=红外热成像图';
    }
    
    // 更新生成的图像
    if (mockResult.images.visible) {
      generatedImages.visible = mockResult.images.visible;
    }
    if (mockResult.images.infrared) {
      generatedImages.infrared = mockResult.images.infrared;
    }
    
    // 更新图像信息和处理时间
    imageInfo.value = mockResult.image_info;
    processingTime.value = Math.round(mockResult.processing_time);
    
    // 更新传感器数据
    if (mockResult.sensor_data) {
      sensorData.value = mockResult.sensor_data;
    }
    
    generatedImagesVisible.value = true;
    ElMessage.success('图像生成成功！');
    
  } catch (error) {
    ElMessage.error('图像生成失败');
  } finally {
    isGenerating.value = false;
  }
};

const saveImages = () => {
  if (generatedImages.visible) {
    saveImage(generatedImages.visible, `${generationConfig.phase}_visible.jpg`);
  }
  if (generatedImages.infrared) {
    saveImage(generatedImages.infrared, `${generationConfig.phase}_infrared.jpg`);
  }
};

const saveImage = (imageSrc: string, fileName: string) => {
  const link = document.createElement('a');
  link.href = imageSrc;
  link.download = fileName;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
};

const zoomIn = (imageType: 'visible' | 'infrared') => {
  if (imageZoom[imageType] < 3) {
    imageZoom[imageType] += 0.1;
  }
};

const zoomOut = (imageType: 'visible' | 'infrared') => {
  if (imageZoom[imageType] > 0.1) {
    imageZoom[imageType] -= 0.1;
  }
};

const resetZoom = (imageType: 'visible' | 'infrared') => {
  imageZoom[imageType] = 1;
};

const handleImageError = (imageType: 'visible' | 'infrared') => {
  ElMessage.error(`${imageType === 'visible' ? '可见光' : '红外'}图像加载失败`);
};

const refreshSensorData = async () => {
  try {
    const response = await fetch('/api/sensors');
    const data = await response.json();
    sensorData.value = data;
    ElMessage.success('传感器数据刷新成功');
  } catch (error) {
    ElMessage.error('传感器数据刷新失败');
  }
};

const getStatusType = (condition: string) => {
  switch (condition) {
    case 'normal': return 'success';
    case 'warning': return 'warning';
    case 'error': return 'danger';
    default: return 'info';
  }
};

// 对比滑块相关
const startDragging = (event: MouseEvent) => {
  isDragging.value = true;
  event.preventDefault();
};

const handleMouseMove = (event: MouseEvent) => {
  if (!isDragging.value || !comparisonSlider.value) return;
  
  const rect = comparisonSlider.value.getBoundingClientRect();
  const position = ((event.clientX - rect.left) / rect.width) * 100;
  sliderPosition.value = Math.max(0, Math.min(100, position));
};

const stopDragging = () => {
  isDragging.value = false;
};

// 生命周期
onMounted(() => {
  document.addEventListener('mousemove', handleMouseMove);
  document.addEventListener('mouseup', stopDragging);
  
  // 初始化时生成一组默认图像
  generateImages();
});

onUnmounted(() => {
  document.removeEventListener('mousemove', handleMouseMove);
  document.removeEventListener('mouseup', stopDragging);
});
</script>

<style scoped>
.image-generation-container {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.main-card {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-content h2 {
  margin: 0;
  font-size: 24px;
  color: #333;
}

.config-card {
  margin-bottom: 20px;
}

.config-header {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.image-display-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.image-item {
  width: 100%;
}

.image-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.image-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.image-header h3 {
  margin: 0;
  font-size: 16px;
  color: #333;
}

.image-wrapper {
  flex: 1;
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f0f0f0;
  position: relative;
}

.generated-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.comparison-card {
  margin-bottom: 20px;
}

.comparison-header {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.comparison-wrapper {
  padding: 20px;
  background-color: #f0f0f0;
}

.comparison-slider {
  position: relative;
  height: 500px;
  overflow: hidden;
  background-color: #fff;
  border: 1px solid #ddd;
}

.comparison-left,
.comparison-right {
  position: absolute;
  top: 0;
  height: 100%;
  overflow: hidden;
}

.comparison-left {
  left: 0;
}

.comparison-right {
  right: 0;
}

.comparison-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.comparison-slider-handle {
  position: absolute;
  top: 0;
  height: 100%;
  width: 4px;
  background-color: #1890ff;
  cursor: ew-resize;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

.comparison-slider-handle::before {
  content: '';
  width: 30px;
  height: 30px;
  background-color: #1890ff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 16px;
  transform: translateX(-50%);
}

.comparison-label {
  position: absolute;
  bottom: 10px;
  left: 10px;
  background-color: rgba(0, 0, 0, 0.5);
  color: white;
  padding: 5px 10px;
  border-radius: 4px;
  font-size: 14px;
}

.info-container {
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 20px;
}

.info-card,
.sensor-card {
  height: 100%;
}

.info-header {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.sensor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.sensor-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
  margin-top: 10px;
}

.sensor-item {
  background-color: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
  text-align: center;
  border: 1px solid #e9ecef;
}

.sensor-name {
  font-size: 14px;
  color: #666;
  margin-bottom: 5px;
}

.sensor-value {
  font-size: 20px;
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
}

.sensor-value.abnormal {
  color: #f56c6c;
}

.sensor-status {
  margin-top: 5px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .info-container {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .image-display-container {
    grid-template-columns: 1fr;
  }
  
  .header-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .comparison-slider {
    height: 300px;
  }
}
</style>