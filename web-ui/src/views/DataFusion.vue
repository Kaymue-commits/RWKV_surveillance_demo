<template>
  <div class="page">
    <el-row :gutter="12">
      <!-- 数据融合子模块列表 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>融合子模块状态</span>
              <el-button size="small" type="primary" text @click="refreshModules">刷新</el-button>
            </div>
          </template>

          <el-form label-width="100px" size="small" style="margin-bottom:8px">
            <el-form-item label="融合模式">
              <el-radio-group v-model="fusionMode" @change="onFusionModeChange">
                <el-radio-button label="realtime">实时融合</el-radio-button>
                <el-radio-button label="batch">批量处理</el-radio-button>
              </el-radio-group>
            </el-form-item>
          </el-form>

          <el-table :data="moduleStatusList" height="280" size="small">
            <el-table-column prop="moduleId" label="模块ID" width="80" />
            <el-table-column prop="moduleName" label="模块名称" />
            <el-table-column prop="status" label="状态" width="80">
              <template #default="scope">
                <el-tag :type="scope.row.status === '运行中' ? 'success' : 'warning'" size="small">
                  {{ scope.row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="processingTime" label="处理时间(ms)" width="120" />
            <el-table-column prop="errorRate" label="错误率(%)" width="100" />
          </el-table>
          <div class="list-footer">
            <el-alert type="info" show-icon title="显示子模块当前运行状态信息" />
          </div>

          <el-card style="margin-top:12px" shadow="hover">
            <template #header>融合参数配置</template>
            <el-form label-width="120px" :disabled="isConfiguring">
              <el-form-item label="同步精度">
                <el-select v-model="syncPrecision" style="width: 220px">
                  <el-option label="高精度(≤5ms)" value="high" />
                  <el-option label="标准(≤10ms)" value="standard" />
                  <el-option label="低延迟(≤20ms)" value="low" />
                </el-select>
              </el-form-item>
              <el-form-item label="融合频率">
                <el-slider v-model="fusionFrequency" :min="1" :max="30" :step="1" show-input />
              </el-form-item>
              <el-form-item label="数据安全">
                <el-tag type="success">SSL/TLS加密</el-tag>
              </el-form-item>
            </el-form>
          </el-card>

          <el-card style="margin-top:16px; border: 2px solid #444; border-radius: 8px;" shadow="always">
            <template #header>
              <div style="font-size: 16px; font-weight: bold; color: #ffffff;">融合服务状态</div>
            </template>
            <div class="ai-service-info">
              <div class="ai-service-item">
                <div class="ai-label">服务状态</div>
                <div class="ai-value">
                  <el-tag :type="serviceStatus ? 'success' : 'danger'" effect="dark" style="font-size: 14px; padding: 8px 12px;">{{ serviceStatus ? '在线' : '离线' }}</el-tag>
                  <span style="margin-left:8px; font-size: 14px; color: #ffffff;">{{ serviceMessage }}</span>
                </div>
              </div>
              <div class="ai-service-item">
                <div class="ai-label">融合延迟</div>
                <div class="ai-value" style="font-size: 16px; font-weight: bold; color: #ffffff;">{{ fusionLatency.toFixed(0) }} ms</div>
              </div>
              <div class="ai-service-item">
                <div class="ai-label">成功率</div>
                <div class="ai-value" style="font-size: 16px; font-weight: bold; color: #ffffff;">{{ fusionSuccessRate.toFixed(2) }}%</div>
              </div>
              <div class="ai-service-item">
                <div class="ai-label">数据流量</div>
                <div class="ai-value" style="font-size: 16px; font-weight: bold; color: #ffffff;">{{ dataThroughput.toFixed(2) }} MB/s</div>
              </div>
            </div>
          </el-card>
        </el-card>
      </el-col>

      <!-- 融合监控与配置 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>融合数据监控</span>
              <div>
                <el-tag v-if="currentModuleName" type="info">当前模块：{{ currentModuleName }}</el-tag>
                <el-tag v-if="isConfiguring" type="warning" style="margin-left:8px">配置中…</el-tag>
                <el-switch style="margin-left:12px" v-model="autoRefresh" active-text="自动刷新" inactive-text="手动刷新" />
              </div>
            </div>
          </template>
          
          <div class="fusion-stats">
            <el-card shadow="always" style="margin-bottom:16px; border: 2px solid #444; border-radius: 8px;">
              <el-row :gutter="16">
                <el-col :span="6">
                  <div class="metric-item">
                    <div class="metric-label">数据同步偏差</div>
                    <div class="metric-value">{{ metrics.syncDeviation.toFixed(2) }} ms</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-item">
                    <div class="metric-label">关联准确率</div>
                    <div class="metric-value">{{ metrics.accuracy.toFixed(2) }}%</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-item">
                    <div class="metric-label">处理帧率</div>
                    <div class="metric-value">{{ metrics.processingFps.toFixed(1) }}</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-item">
                    <div class="metric-label">数据维度</div>
                    <div class="metric-value">{{ metrics.dimension }}</div>
                  </div>
                </el-col>
              </el-row>
            </el-card>
          </div>
          
          <div class="controls">
            <el-button v-if="!isProcessing" type="primary" :disabled="!canProcess" @click="startProcessing">开始融合处理</el-button>
            <el-button v-else type="warning" :disabled="!isProcessing" @click="stopProcessing">停止处理</el-button>
            <el-button type="default" :disabled="!canReset" @click="resetFusion">重置融合参数</el-button>
          </div>
          
          <!-- 子模块快速访问 -->
          <el-card shadow="always" style="margin-top:16px; border: 2px solid #444; border-radius: 8px;">
            <template #header>快速访问子模块</template>
            <div class="submodules-quick-access">
              <el-button type="primary" class="submodule-btn" @click="navigateToSubmodule('spatial-temporal')">时空对齐</el-button>
              <el-button type="primary" class="submodule-btn" @click="navigateToSubmodule('feature-extraction')">特征提取与融合</el-button>
              <el-button type="primary" class="submodule-btn" @click="navigateToSubmodule('data-storage')">数据存储与交互</el-button>
              <el-button type="primary" class="submodule-btn" @click="navigateToSubmodule('transformer-scenario')">变压器场景处理</el-button>
            </div>
          </el-card>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top:12px" shadow="hover">
      <template #header>融合模块状态</template>
      <el-table :data="moduleStatusList" border size="small">
        <el-table-column prop="moduleId" label="模块ID" width="100" />
        <el-table-column prop="moduleName" label="模块名称" width="180" />
        <el-table-column prop="status" label="状态" width="100" />
        <el-table-column prop="syncTime" label="同步时间" width="150" />
        <el-table-column prop="dataSources" label="数据源数量" width="120" />
        <el-table-column prop="processingTime" label="处理时间(ms)" width="120" />
        <el-table-column prop="errorRate" label="错误率(%)" width="100" />
      </el-table>
    </el-card>


  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()

// 融合模块数据
const fusionModules = ref([
  { id: '1.2.1', name: '时空对齐', status: 'active' },
  { id: '1.2.2', name: '特征提取与融合', status: 'active' },
  { id: '1.3', name: '数据存储与交互', status: 'active' }
])

// 模块状态列表
const moduleStatusList = ref([
  { moduleId: '1.2.1', moduleName: '时空对齐', status: '运行中', syncTime: '2024-01-01 12:00:00.123', dataSources: 3, processingTime: 8, errorRate: 0 },
  { moduleId: '1.2.2', moduleName: '特征提取与融合', status: '运行中', syncTime: '2024-01-01 12:00:00.124', dataSources: 2, processingTime: 15, errorRate: 0 },
  { moduleId: '1.3', moduleName: '数据存储与交互', status: '运行中', syncTime: '2024-01-01 12:00:00.125', dataSources: 5, processingTime: 3, errorRate: 0 }
])

// 响应式数据
const fusionMode = ref('realtime')
const syncPrecision = ref('standard')
const fusionFrequency = ref(10)
const serviceStatus = ref(true)
const serviceMessage = ref('正常运行')
const fusionLatency = ref(12.5)
const fusionSuccessRate = ref(99.95)
const dataThroughput = ref(2.34)
const currentModuleName = ref('')
const isConfiguring = ref(false)
const autoRefresh = ref(true)
const isProcessing = ref(false)
const canProcess = ref(true)
const canReset = ref(true)
const activeFusionTab = ref('0')
const fusionUpdateTime = ref('2024-01-01 12:00:00')

// 性能指标
const metrics = reactive({
  syncDeviation: 8.2,
  accuracy: 99.85,
  processingFps: 12.5,
  dimension: 5
})

// 时间同步数据
const timeSyncData = ref([
  { sourceId: 'S01', syncDeviation: 5.2, status: '正常' },
  { sourceId: 'S02', syncDeviation: 8.7, status: '正常' },
  { sourceId: 'S03', syncDeviation: 3.1, status: '正常' }
])

// 空间对齐数据
const spatialAlignment = reactive({
  precision: 2,
  status: 'normal'
})

// 数据关联度
const dataCorrelation = reactive({
  degree: 0.97,
  status: 'normal'
})

// 特征提取效率
const featureExtraction = reactive({
  efficiency: 42.3,
  status: 'normal'
})

// 权重分配
const weights = reactive({
  image: 0.4,
  sensor: 0.4,
  history: 0.2
})

// 存储状态
const storage = reactive({
  capacity: {
    used: 125,
    total: 500,
    usage: 25,
    status: 'normal'
  },
  performance: {
    readLatency: 12.5,
    writeLatency: 23.1,
    status: 'normal'
  }
})

// API状态
const api = reactive({
  status: {
    successRate: 99.98,
    responseTime: 18.2,
    status: 'normal'
  }
})

// 计算属性
const canAnalyze = computed(() => serviceStatus.value)
const canRestart = computed(() => !isConfiguring.value)

// 新增：图片和对齐数据 - 优化变压器红外图片展示
const currentImage = ref({
  id: 'IR-TR-001',
  url: 'https://picsum.photos/seed/transformer-infrared/800/600', // 使用seed确保显示相关图片
  description: '变压器红外图像',
  timestamp: new Date().toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    fractionalSecondDigits: 3
  }),
  resolution: '1920x1080',
  type: '红外图像',
  device: 'FLIR T640'
})

// 增强的对齐数据，包含坐标匹配标记和完整的时空对齐证据
const alignmentData = reactive({
  status: '正常',
  timestamp: currentImage.value.timestamp,
  refTimestamp: new Date(Date.now() - 2).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    fractionalSecondDigits: 3
  }),
  timeDeviation: 2.1,
  coordinates: [120.5, 30.2, 15.8],
  precision: 2.5,
  confidence: 0.985,
  // 坐标匹配标记，用于在图片上直观显示传感器位置
  coordinatesMarkers: [
    { x: 35, y: 45, label: '温度传感器-1', value: '65.2°C', color: '#ff0000' },
    { x: 62, y: 38, label: '温度传感器-2', value: '63.8°C', color: '#ff6600' },
    { x: 48, y: 65, label: '温度传感器-3', value: '68.5°C', color: '#ff0066' },
    { x: 55, y: 52, label: '热点区域', value: '72.1°C', color: '#cc0000' }
  ],
  // 增强的传感器数据，包含坐标匹配度
  sensorData: [
    { type: '温度', value: 65.2, unit: '°C', status: 'normal', coordinateMatch: 0.98, sensorId: 'SNS-IR-TEMP-001' },
    { type: '湿度', value: 45.8, unit: 'RH%', status: 'normal', coordinateMatch: 0.95, sensorId: 'SNS-ENV-HUM-001' },
    { type: '压力', value: 1.2, unit: 'bar', status: 'normal', coordinateMatch: 0.99, sensorId: 'SNS-MECH-PRES-001' },
    { type: '电流', value: 15.7, unit: 'A', status: 'warning', coordinateMatch: 0.97, sensorId: 'SNS-ELEC-CUR-001' },
    { type: '电压', value: 220.5, unit: 'V', status: 'normal', coordinateMatch: 0.96, sensorId: 'SNS-ELEC-VOLT-001' }
  ]
})

// 新增：监控状态
const isMonitoring = ref(false)
const monitoringStats = reactive({
  updateFrequency: 10,
  lastUpdate: '2024-01-01 12:00:00.123',
  currentStatus: 'normal',
  statusChanges: 0,
  alertLevel: '低',
  anomalyCount: 0
})

let monitoringInterval = null

// 子模块映射
const submoduleMap = {
  'spatial-temporal': '时空对齐',
  'feature-extraction': '特征提取与融合',
  'data-storage': '数据存储与交互',
  'transformer-scenario': '变压器场景处理'
}

// 当前模块名称（已在上方声明）

// 方法
function refreshModules() {
  // 模拟刷新数据
  moduleStatusList.value.forEach(module => {
    module.processingTime = Math.floor(Math.random() * 50) + 10
    module.errorRate = parseFloat((Math.random() * 1).toFixed(2))
  })
  ElMessage.success('模块状态已刷新')
}

// 导航到子模块
function navigateToSubmodule(submodule: string) {
  currentModuleName.value = submoduleMap[submodule] || '未知模块'
  
  // 模拟导航行为
  switch(submodule) {
    case 'spatial-temporal':
      ElMessage.success('导航到时空对齐模块')
      router.push('/data-fusion/spatial-temporal')
      break
    case 'feature-extraction':
      ElMessage.success('导航到特征提取与融合模块')
      break
    case 'data-storage':
      ElMessage.success('导航到数据存储与交互模块')
      break
    case 'transformer-scenario':
      ElMessage.success('导航到变压器场景处理模块')
      // 实际导航到变压器场景处理模块
      router.push('/data-fusion/transformer-scenario')
      break
    default:
      ElMessage.warning('未知的子模块')
  }
}

function onFusionModeChange() {
  // 切换融合模式
}

function startProcessing() {
  isProcessing.value = true
  ElMessage.success('融合处理已开始')
}

function stopProcessing() {
  isProcessing.value = false
  ElMessage.info('融合处理已停止')
}

function processControl(action) {
  ElMessage.info(`${action}操作已执行`)
}

function resetFusion() {
  // 重置融合参数
}

// 生命周期
onMounted(() => {
  // 初始化数据
})

// 在组件销毁时清理定时器
onUnmounted(() => {
  stopMonitoring()
})
</script>

<style scoped>
.page {
  padding: 12px;
  background-color: #012136;
  color: #a3c8e0;
  min-height: 100vh;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.list-footer {
  margin-top: 8px;
}

.fusion-stats {
  margin-bottom: 16px;
}

.controls {
  margin-top: 16px;
  display: flex;
  gap: 12px;
}

.submodules-quick-access {
  display: flex;
  gap: 16px;
  padding: 16px 0;
}

.submodule-btn {
  min-width: 180px;
}

.ai-service-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ai-service-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.ai-label {
  font-size: 14px;
  color: #a3c8e0;
}

.ai-value {
  display: flex;
  align-items: center;
}

.metric-item {
  text-align: center;
}

.metric-label {
  font-size: 14px;
  color: #a3c8e0;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 20px;
  font-weight: bold;
  color: #ffffff;
}

.sensor-card {
  height: 100%;
}

.sensor-header {
  font-size: 16px;
  font-weight: 500;
  color: #a3c8e0;
}

.sensor-metric {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px 0;
}

.sensor-value {
  font-size: 32px;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 8px;
}

.sensor-label {
  font-size: 16px;
  color: #a3c8e0;
  margin-bottom: 4px;
}

.sensor-range,
.sensor-precision {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.sensor-status {
  margin-top: 8px;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 14px;
}

.sensor-status.normal {
  background-color: #67c23a;
  color: #ffffff;
}

.sensor-status.abnormal {
  background-color: #f56c6c;
  color: #ffffff;
}

.sensor-status.warning {
  background-color: #e6a23c;
  color: #ffffff;
}

.sensor-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #024a70;
  font-size: 12px;
}

.update-time,
.update-cycle,
.signal-type,
.feature {
  flex: 1;
  text-align: center;
}

/* 新增：图片展示相关样式 */
.image-display-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 400px;
}

.image-container {
  width: 100%;
  min-height: 320px;
  margin-bottom: 12px;
  background-color: #011a2c;
  border: 1px solid #024a70;
  border-radius: 4px;
  overflow: hidden;
}

.image-wrapper {
  position: relative;
  width: 100%;
  height: 320px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.display-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  transition: transform 0.3s ease;
}

.display-image:hover {
  transform: scale(1.02);
}

/* 坐标匹配标记 */
.image-markers {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.marker {
  position: absolute;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 12px;
  cursor: pointer;
  pointer-events: all;
  transition: transform 0.2s ease;
  box-shadow: 0 0 8px rgba(255, 255, 255, 0.5);
}

.marker:hover {
  transform: scale(1.2);
  z-index: 10;
}

.marker-label {
  text-shadow: 0 0 4px rgba(0, 0, 0, 0.8);
}

.image-placeholder {
  width: 100%;
  height: 320px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px dashed #024a70;
  border-radius: 4px;
  margin-bottom: 12px;
}

.image-meta {
  background-color: #011a2c;
  padding: 12px;
  border-radius: 4px;
  border: 1px solid #024a70;
}

.meta-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.meta-item:last-child {
  margin-bottom: 0;
}

.meta-label {
  font-size: 14px;
  color: #666;
}

.meta-value {
  font-size: 14px;
  color: #ffffff;
  font-weight: 500;
}

/* 新增：对齐数据展示相关样式 */
.alignment-data-container {
  height: 100%;
  overflow-y: auto;
}

/* 时间同步证据样式 */
.time-sync-evidence {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sync-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 12px;
  background-color: #011a2c;
  border-radius: 4px;
}

.sync-label {
  font-size: 14px;
  color: #a3c8e0;
}

.sync-value {
  font-size: 14px;
  font-weight: 500;
  color: #ffffff;
}

.sync-deviation-normal {
  color: #67c23a !important;
}

.sync-deviation-warning {
  color: #e6a23c !important;
}

/* 空间坐标对齐样式 */
.coordinate-alignment {
  display: flex;
  gap: 16px;
}

.coordinate-item {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  background-color: #011a2c;
  border-radius: 4px;
  border: 1px solid #024a70;
}

.coordinate-axis {
  font-weight: bold;
  color: #409eff;
}

.coordinate-value {
  color: #ffffff;
}

/* 置信度提示样式 */
.confidence-hint {
  margin-top: 4px;
  font-size: 12px;
  color: #666;
  text-align: right;
}

/* 新增：监控功能相关样式 */
.monitoring-features {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #024a70;
}

.monitoring-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.monitoring-label {
  font-size: 14px;
  color: #a3c8e0;
}

.monitoring-value {
  font-size: 16px;
  font-weight: bold;
  color: #ffffff;
  display: flex;
  align-items: center;
  gap: 8px;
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