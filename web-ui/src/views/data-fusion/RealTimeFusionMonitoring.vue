<template>
  <div class="monitoring-page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>实时融合数据监测</span>
          <div class="header-controls">
            <el-tag v-if="isMonitoring" type="warning" effect="dark">监控中</el-tag>
            <el-button size="small" type="primary" @click="startMonitoring" :disabled="isMonitoring">开始监控</el-button>
            <el-button size="small" @click="stopMonitoring" :disabled="!isMonitoring">停止监控</el-button>
          </div>
        </div>
      </template>

      <el-tabs v-model="activeTab" type="card">
        <el-tab-pane label="时空对齐数据" name="alignment">
          <el-row :gutter="16">
            <!-- 图片展示区域 -->
            <el-col :span="12">
              <div class="image-display-container">
                <div class="image-container">
                  <div class="image-wrapper">
                    <img 
                      :src="currentImage.url" 
                      :alt="currentImage.description"
                      class="display-image"
                      @error="handleImageError"
                    />
                    <!-- 坐标匹配标记 -->
                    <div class="image-markers">
                      <div 
                        v-for="(marker, index) in alignmentData.coordinatesMarkers" 
                        :key="index"
                        class="marker"
                        :style="{
                          left: marker.x + '%',
                          top: marker.y + '%',
                          backgroundColor: marker.color
                        }"
                      >
                        <span class="marker-label">{{ marker.value }}</span>
                      </div>
                    </div>
                  </div>
                </div>
                
                <!-- 图片元数据 -->
                <div class="image-meta">
                  <div class="meta-item">
                    <span class="meta-label">设备ID:</span>
                    <span class="meta-value">{{ currentImage.device }}</span>
                  </div>
                  <div class="meta-item">
                    <span class="meta-label">分辨率:</span>
                    <span class="meta-value">{{ currentImage.resolution }}</span>
                  </div>
                  <div class="meta-item">
                    <span class="meta-label">时间戳:</span>
                    <span class="meta-value">{{ currentImage.timestamp }}</span>
                  </div>
                  <div class="meta-item">
                    <span class="meta-label">图片类型:</span>
                    <span class="meta-value">{{ currentImage.type }}</span>
                  </div>
                </div>
              </div>
            </el-col>

            <!-- 对齐数据展示区域 -->
            <el-col :span="12">
              <div class="alignment-data-container">
                <el-card shadow="always">
                  <template #header>时空对齐证据</template>
                  
                  <!-- 时间同步证据 -->
                  <div class="time-sync-evidence">
                    <div class="sync-item">
                      <span class="sync-label">当前时间戳</span>
                      <span class="sync-value">{{ alignmentData.timestamp }}</span>
                    </div>
                    <div class="sync-item">
                      <span class="sync-label">参考时间戳</span>
                      <span class="sync-value">{{ alignmentData.refTimestamp }}</span>
                    </div>
                    <div class="sync-item">
                      <span class="sync-label">时间偏差</span>
                      <span 
                        class="sync-value"
                        :class="alignmentData.timeDeviation < 10 ? 'sync-deviation-normal' : 'sync-deviation-warning'"
                      >
                        {{ alignmentData.timeDeviation }} ms
                      </span>
                    </div>
                  </div>
                </el-card>

                <!-- 坐标对齐数据 -->
                <el-card shadow="always" style="margin-top: 16px;">
                  <template #header>坐标对齐数据</template>
                  
                  <div class="coordinate-alignment">
                    <div class="coordinate-item" v-for="(coord, index) in alignmentData.coordinates" :key="index">
                      <span class="coordinate-axis">{{ ['X', 'Y', 'Z'][index] }}</span>
                      <span class="coordinate-value">{{ coord }}</span>
                    </div>
                  </div>
                  
                  <div class="sync-item">
                    <span class="sync-label">空间精度</span>
                    <span class="sync-value">{{ alignmentData.precision }} m</span>
                  </div>
                  
                  <div class="sync-item">
                    <span class="sync-label">置信度</span>
                    <span 
                      class="sync-value"
                      :style="{ color: getConfidenceColor(alignmentData.confidence) }"
                    >
                      {{ (alignmentData.confidence * 100).toFixed(1) }}%
                    </span>
                  </div>
                  
                  <div class="confidence-hint">
                    置信度表示时空对齐的可靠程度，95%以上为高可信度
                  </div>
                </el-card>
              </div>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 关联传感器数据 -->
        <el-tab-pane label="关联传感器数据" name="sensors">
          <el-table :data="alignmentData.sensorData" stripe border size="small">
            <el-table-column prop="sensorId" label="传感器ID" width="140" />
            <el-table-column prop="type" label="数据类型" width="100" />
            <el-table-column prop="value" label="数值" width="100" />
            <el-table-column prop="unit" label="单位" width="80" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag 
                  :type="{
                    normal: 'success',
                    warning: 'warning',
                    abnormal: 'danger'
                  }[scope.row.status] || 'info'"
                  size="small"
                >
                  {{ {
                    normal: '正常',
                    warning: '警告',
                    abnormal: '异常'
                  }[scope.row.status] || '未知' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="coordinateMatch" label="坐标匹配度" width="120">
              <template #default="scope">
                <div class="match-info">
                  <span 
                    :style="{ color: getMatchColor(scope.row.coordinateMatch) }"
                  >
                    {{ (scope.row.coordinateMatch * 100).toFixed(1) }}%
                  </span>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- 监控功能区域 -->
        <el-tab-pane label="监控功能" name="monitoring">
          <el-row :gutter="16">
            <el-col :span="12">
              <el-card shadow="always">
                <template #header>实时数据更新</template>
                <div class="monitoring-features">
                  <div class="monitoring-item">
                    <span class="monitoring-label">更新频率</span>
                    <span class="monitoring-value">
                      {{ monitoringStats.updateFrequency }}次/秒
                    </span>
                  </div>
                  <div class="monitoring-item">
                    <span class="monitoring-label">最后更新</span>
                    <span class="monitoring-value">
                      {{ monitoringStats.lastUpdate }}
                    </span>
                  </div>
                  <div class="monitoring-item">
                    <span class="monitoring-label">当前状态</span>
                    <span class="monitoring-value">
                      <el-tag 
                        :type="{
                          normal: 'success',
                          abnormal: 'danger'
                        }[monitoringStats.currentStatus] || 'info'"
                      >
                        {{ {
                          normal: '正常',
                          abnormal: '异常'
                        }[monitoringStats.currentStatus] || '未知' }}
                      </el-tag>
                    </span>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="always">
                <template #header>状态变化提醒</template>
                <div class="monitoring-features">
                  <div class="monitoring-item">
                    <span class="monitoring-label">状态变化次数</span>
                    <span class="monitoring-value">
                      {{ monitoringStats.statusChanges }}
                    </span>
                  </div>
                  <div class="monitoring-item">
                    <span class="monitoring-label">预警等级</span>
                    <span class="monitoring-value">
                      <el-tag 
                        :type="getAlertLevelType(monitoringStats.alertLevel)"
                      >
                        {{ monitoringStats.alertLevel }}
                      </el-tag>
                    </span>
                  </div>
                  <div class="monitoring-item">
                    <span class="monitoring-label">异常计数</span>
                    <span class="monitoring-value">
                      {{ monitoringStats.anomalyCount }}
                    </span>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>

          <el-card shadow="always" style="margin-top: 16px;">
            <template #header>异常预警</template>
            <el-alert 
              v-if="monitoringStats.currentStatus === 'abnormal'"
              :type="getAlertLevelType(monitoringStats.alertLevel)"
              :title="`检测到${monitoringStats.alertLevel}等级异常，共${monitoringStats.anomalyCount}个异常点`"
              show-icon
            >
              建议检查数据来源和融合算法，确保时空对齐准确性
            </el-alert>
            <el-alert 
              v-else
              type="success"
              title="系统运行正常，未检测到异常"
              show-icon
            >
              时空对齐数据保持稳定，数据融合质量良好
            </el-alert>
          </el-card>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 特征融合数据 -->
    <el-card shadow="hover" style="margin-top: 16px;">
      <template #header>特征融合数据</template>
      <div class="feature-fusion">
        <el-row :gutter="16">
          <el-col :span="8">
            <div class="feature-card">
              <h3>时间同步偏差</h3>
              <div class="feature-value">{{ alignmentData.timeDeviation.toFixed(2) }} ms</div>
              <div class="feature-status">
                <el-tag :type="alignmentData.timeDeviation < 10 ? 'success' : 'warning'">
                  {{ alignmentData.timeDeviation < 10 ? '正常' : '偏高' }}
                </el-tag>
              </div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="feature-card">
              <h3>空间对齐精度</h3>
              <div class="feature-value">{{ alignmentData.precision.toFixed(2) }} m</div>
              <div class="feature-status">
                <el-tag :type="alignmentData.precision < 3 ? 'success' : 'warning'">
                  {{ alignmentData.precision < 3 ? '高精度' : '一般' }}
                </el-tag>
              </div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="feature-card">
              <h3>匹配置信度</h3>
              <div class="feature-value">{{ (alignmentData.confidence * 100).toFixed(1) }}%</div>
              <div class="feature-status">
                <el-tag :type="alignmentData.confidence > 0.95 ? 'success' : 'warning'">
                  {{ alignmentData.confidence > 0.95 ? '高' : '中' }}
                </el-tag>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>
    </el-card>

    <!-- 数据存储状态 -->
    <el-card shadow="hover" style="margin-top: 16px;">
      <template #header>数据存储状态</template>
      <el-tabs v-model="activeStorageTab" type="card">
        <el-tab-pane label="存储容量" name="capacity">
          <el-row :gutter="16">
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ storage.capacity.used }}</div>
                  <div class="sensor-label">已用容量 (GB)</div>
                  <div class="sensor-range">总容量: {{ storage.capacity.total }} GB</div>
                  <div class="sensor-status" :class="storage.capacity.status">
                    {{ storage.capacity.usage }}% 已使用
                  </div>
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ storage.capacity.total - storage.capacity.used }}</div>
                  <div class="sensor-label">可用容量 (GB)</div>
                  <div class="sensor-range">{{ (100 - storage.capacity.usage).toFixed(1) }}% 可用</div>
                  <div class="sensor-status normal">
                    状态良好
                  </div>
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ storage.capacity.usage }}</div>
                  <div class="sensor-label">使用率 (%)</div>
                  <div class="sensor-range">
                    <el-progress 
                      :percentage="storage.capacity.usage" 
                      :status="storage.capacity.usage > 80 ? 'warning' : 'success'"
                      :stroke-width="8"
                    />
                  </div>
                </div>
              </div>
            </el-col>
          </el-row>
        </el-tab-pane>
        <el-tab-pane label="数据访问性能" name="performance">
          <el-row :gutter="16">
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ storage.performance.readLatency }}</div>
                  <div class="sensor-label">读取延迟 (ms)</div>
                  <div class="sensor-precision">精度: ±0.5ms</div>
                  <div class="sensor-status" :class="storage.performance.status">
                    {{ storage.performance.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ storage.performance.writeLatency }}</div>
                  <div class="sensor-label">写入延迟 (ms)</div>
                  <div class="sensor-precision">精度: ±0.5ms</div>
                  <div class="sensor-status" :class="storage.performance.status">
                    {{ storage.performance.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ (1000 / (storage.performance.readLatency + storage.performance.writeLatency)).toFixed(1) }}</div>
                  <div class="sensor-label">IOPS</div>
                  <div class="sensor-range">每秒读写操作次数</div>
                  <div class="sensor-status" :class="storage.performance.status">
                    {{ storage.performance.status === 'normal' ? '良好' : '较差' }}
                  </div>
                </div>
              </div>
            </el-col>
          </el-row>
        </el-tab-pane>
        <el-tab-pane label="API接口状态" name="api">
          <el-row :gutter="16">
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ api.status.successRate.toFixed(2) }}</div>
                  <div class="sensor-label">成功率 (%)</div>
                  <div class="sensor-range">接口调用成功百分比</div>
                  <div class="sensor-status" :class="api.status.status">
                    {{ api.status.status === 'normal' ? '优秀' : '异常' }}
                  </div>
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ api.status.responseTime }}</div>
                  <div class="sensor-label">响应时间 (ms)</div>
                  <div class="sensor-range">API请求平均响应时间</div>
                  <div class="sensor-status" :class="api.status.status">
                    {{ api.status.status === 'normal' ? '快速' : '较慢' }}
                  </div>
                </div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="sensor-card">
                <div class="sensor-metric">
                  <div class="sensor-value">{{ dataThroughput.toFixed(2) }}</div>
                  <div class="sensor-label">数据流量 (MB/s)</div>
                  <div class="sensor-range">当前API数据传输速率</div>
                  <div class="sensor-status" :class="api.status.status">
                    {{ api.status.status === 'normal' ? '稳定' : '波动' }}
                  </div>
                </div>
              </div>
            </el-col>
          </el-row>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

// 激活的标签页
const activeTab = ref('alignment')
const activeStorageTab = ref('capacity')

// 图片与对齐数据展示相关数据
const currentImage = ref({
  id: 'IR-TR-001',
  url: 'https://picsum.photos/seed/transformer-infrared/800/600',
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

// 监控状态
const isMonitoring = ref(false)
const monitoringStats = reactive({
  updateFrequency: 10,
  lastUpdate: '2024-01-01 12:00:00.123',
  currentStatus: 'normal',
  statusChanges: 0,
  alertLevel: '低',
  anomalyCount: 0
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

// 数据流量
const dataThroughput = ref(2.34)

let monitoringInterval = null

// 监控相关方法
function startMonitoring() {
  // 清除可能存在的旧定时器
  stopMonitoring()
  
  // 启动定时更新
  monitoringInterval = setInterval(() => {
    updateMonitoringData()
  }, 1000) // 每秒更新一次
  
  // 显示监控开始消息
  ElMessage.success('实时监控已激活')
}

function stopMonitoring() {
  if (monitoringInterval) {
    clearInterval(monitoringInterval)
    monitoringInterval = null
  }
}

function getConfidenceColor(confidence) {
  if (confidence >= 0.95) return '#67c23a'
  if (confidence >= 0.8) return '#e6a23c'
  return '#f56c6c'
}

function getMatchColor(match) {
  if (match >= 0.9) return '#67c23a'
  if (match >= 0.8) return '#e6a23c'
  return '#f56c6c'
}

function updateMonitoringData() {
  // 更新时间戳
  const now = new Date()
  const currentTimestamp = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    fractionalSecondDigits: 3
  })
  
  monitoringStats.lastUpdate = currentTimestamp
  
  // 更新图片和对齐数据的时间戳，确保时空同步
  currentImage.value.timestamp = currentTimestamp
  alignmentData.timestamp = currentTimestamp
  alignmentData.refTimestamp = new Date(now.getTime() - Math.random() * 5).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    fractionalSecondDigits: 3
  })
  
  // 模拟状态变化
  if (Math.random() < 0.2) { // 20%概率状态变化
    const newStatus = monitoringStats.currentStatus === 'normal' ? 'abnormal' : 'normal'
    monitoringStats.currentStatus = newStatus
    monitoringStats.statusChanges++
    
    // 显示状态变化通知
    ElMessage({
      message: `状态变化: ${newStatus === 'normal' ? '恢复正常' : '出现异常'}`,
      type: newStatus === 'normal' ? 'success' : 'warning'
    })
    
    // 异常时更新预警信息
    if (newStatus === 'abnormal') {
      const alertLevels = ['低', '中', '高']
      monitoringStats.alertLevel = alertLevels[Math.floor(Math.random() * alertLevels.length)]
      monitoringStats.anomalyCount = Math.floor(Math.random() * 5) + 1
      
      // 高等级预警时显示弹窗
      if (monitoringStats.alertLevel === '高') {
        ElMessageBox.warning('检测到高等级异常，请及时处理！', '异常预警', {
          confirmButtonText: '确认',
          type: 'warning'
        })
      }
    }
  }
  
  // 更新时空对齐数据
  alignmentData.timeDeviation = parseFloat((Math.random() * 4 + 0.5).toFixed(2))
  alignmentData.precision = Math.max(0.1, parseFloat((alignmentData.precision + (Math.random() - 0.5) * 0.1).toFixed(2)))
  alignmentData.confidence = parseFloat((0.95 + Math.random() * 0.05).toFixed(3))
  
  // 更新传感器数据，并确保与图像上的标记点关联
  alignmentData.sensorData.forEach((sensor, index) => {
    if (sensor.type === '温度') {
      // 温度数据与图像标记点关联，展示数据与图像的对应关系
      const markerIndex = index % alignmentData.coordinatesMarkers.length
      const baseTemp = parseFloat(alignmentData.coordinatesMarkers[markerIndex].value)
      sensor.value = parseFloat((baseTemp + (Math.random() - 0.5) * 0.3).toFixed(1))
      
      // 同步更新标记点温度，确保数据一致性
      alignmentData.coordinatesMarkers[markerIndex].value = sensor.value + '°C'
      
      // 根据温度更新状态
      sensor.status = sensor.value > 85 ? 'warning' : 'normal'
    } else if (sensor.type === '电流') {
      sensor.value = parseFloat((15.7 + (Math.random() - 0.5) * 1).toFixed(1))
      sensor.status = sensor.value > 25 ? 'warning' : 'normal'
    } else if (sensor.type === '湿度') {
      sensor.value = parseFloat((45.8 + (Math.random() - 0.5) * 2).toFixed(1))
    }
    
    // 更新坐标匹配度，展示时空对齐的精确性
    sensor.coordinateMatch = parseFloat((0.95 + Math.random() * 0.05).toFixed(2))
  })
}

function handleImageError(event) {
  // 设置专用的变压器红外图像备用图
  currentImage.value.url = 'https://via.placeholder.com/800x600?text=变压器红外图像'
}

function getAlertLevelType(level) {
  switch(level) {
    case '低': return 'info'
    case '中': return 'warning'
    case '高': return 'danger'
    default: return 'info'
  }
}

// 生命周期
onMounted(() => {
  startMonitoring()
})

// 在组件销毁时清理定时器
onUnmounted(() => {
  stopMonitoring()
})
</script>

<style scoped>
.monitoring-page {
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

.header-controls {
  display: flex;
  gap: 8px;
  align-items: center;
}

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

.alignment-data-container {
  height: 100%;
  overflow-y: auto;
}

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

.coordinate-alignment {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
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

.confidence-hint {
  margin-top: 4px;
  font-size: 12px;
  color: #666;
  text-align: right;
}

.monitoring-features {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #024a70;
}

.monitoring-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.monitoring-item:last-child {
  margin-bottom: 0;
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

.match-info {
  display: flex;
  align-items: center;
  gap: 4px;
}

.feature-fusion {
  padding: 8px 0;
}

.feature-card {
  background-color: #011a2c;
  border-radius: 8px;
  padding: 16px;
  border: 1px solid #024a70;
  text-align: center;
  height: 100%;
}

.feature-card h3 {
  margin: 0 0 8px 0;
  color: #a3c8e0;
  font-size: 16px;
  font-weight: 500;
}

.feature-value {
  font-size: 32px;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 8px;
}

.feature-status {
  margin-top: 8px;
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
</style>