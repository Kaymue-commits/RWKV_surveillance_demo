<template>
  <div class="page">
    <el-row :gutter="12">
      <!-- 左侧参数配置区域 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>存储配置</span>
              <el-button size="small" type="primary" text @click="resetStorageConfig">重置</el-button>
            </div>
          </template>

          <el-form label-width="120px" :model="storageConfig" style="margin-bottom: 16px;">
            <el-form-item label="存储周期">
              <el-input-number v-model="storageConfig.retentionPeriod" :min="1" :max="12" :step="1" />
              <span style="margin-left:8px">个月</span>
            </el-form-item>
            
            <el-form-item label="视频压缩标准">
              <el-select v-model="storageConfig.videoCompression" style="width: 100%;">
                <el-option label="H.264" value="h264" />
                <el-option label="H.265" value="h265" />
                <el-option label="AV1" value="av1" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="视频质量">
              <el-slider v-model="storageConfig.videoQuality" :min="1" :max="10" :step="1" />
              <span style="margin-left:8px">{{ storageConfig.videoQuality }}/10</span>
            </el-form-item>
            
            <el-form-item label="数据库类型">
              <el-select v-model="storageConfig.databaseType" style="width: 100%;">
                <el-option label="TimescaleDB" value="timescaledb" />
                <el-option label="InfluxDB" value="influxdb" />
                <el-option label="Prometheus" value="prometheus" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="写入性能目标">
              <el-input-number v-model="storageConfig.writePerformanceTarget" :min="100" :max="5000" :step="100" />
              <span style="margin-left:8px">条/秒</span>
            </el-form-item>
            
            <el-form-item label="数据备份频率">
              <el-select v-model="storageConfig.backupFrequency" style="width: 100%;">
                <el-option label="每日" value="daily" />
                <el-option label="每周" value="weekly" />
                <el-option label="每月" value="monthly" />
              </el-select>
            </el-form-item>
          </el-form>

          <div class="operation-buttons">
            <el-button type="primary" @click="applyStorageConfig">应用配置</el-button>
            <el-button @click="saveStorageConfig">保存配置</el-button>
            <el-button @click="loadStorageConfig">加载配置</el-button>
          </div>
        </el-card>

        <el-card style="margin-top:12px" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>数据交互配置</span>
              <el-tag :type="interfaceStatus === 'active' ? 'success' : 'info'" :effect="'dark'">{{ interfaceStatusText }}</el-tag>
            </div>
          </template>

          <el-form label-width="120px" :model="interactionConfig" style="margin-bottom: 16px;">
            <el-form-item label="支持协议">
              <el-checkbox-group v-model="interactionConfig.supportedProtocols">
                <el-checkbox label="restful">RESTful</el-checkbox>
                <el-checkbox label="mqtt">MQTT</el-checkbox>
                <el-checkbox label="websocket">WebSocket</el-checkbox>
              </el-checkbox-group>
            </el-form-item>
            
            <el-form-item label="安全机制">
              <el-select v-model="interactionConfig.securityMechanism" style="width: 100%;">
                <el-option label="SSL/TLS" value="ssl_tls" />
                <el-option label="JWT Token" value="jwt" />
                <el-option label="OAuth2.0" value="oauth2" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="接口超时时间">
              <el-input-number v-model="interactionConfig.timeout" :min="1" :max="60" :step="1" />
              <span style="margin-left:8px">秒</span>
            </el-form-item>
            
            <el-form-item label="最大并发连接">
              <el-input-number v-model="interactionConfig.maxConcurrentConnections" :min="10" :max="1000" :step="10" />
              <span style="margin-left:8px">个</span>
            </el-form-item>
            
            <el-form-item>
              <el-checkbox v-model="interactionConfig.enableRateLimiting">启用接口限流</el-checkbox>
            </el-form-item>
            
            <el-form-item label="API文档访问">
              <el-button type="primary" @click="openApiDocs">查看文档</el-button>
            </el-form-item>
          </el-form>

          <div class="operation-buttons">
            <el-button type="primary" @click="applyInteractionConfig">应用配置</el-button>
            <el-button @click="saveInteractionConfig">保存配置</el-button>
            <el-button @click="loadInteractionConfig">加载配置</el-button>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧数据展示区域 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>存储状态监控</span>
              <div>
                <el-tag v-if="isMonitoring" type="warning" effect="dark">监控中</el-tag>
                <el-button size="small" type="primary" @click="startMonitoring" :disabled="isMonitoring">开始监控</el-button>
                <el-button size="small" @click="stopMonitoring" :disabled="!isMonitoring">停止监控</el-button>
              </div>
            </div>
          </template>
          
          <el-tabs v-model="activeTab" type="border-card">
            <el-tab-pane label="存储容量">
              <el-row :gutter="16" style="margin-bottom:16px;">
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">总存储容量</div>
                    <div class="metric-value">{{ storageMetrics.totalCapacity }} TB</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">已使用空间</div>
                    <div class="metric-value">{{ storageMetrics.usedCapacity }} TB</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">剩余空间</div>
                    <div class="metric-value">{{ storageMetrics.freeCapacity }} TB</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">使用率</div>
                    <div class="metric-value">{{ storageMetrics.usagePercentage }}%</div>
                  </div>
                </el-col>
              </el-row>
              
              <el-progress :percentage="storageMetrics.usagePercentage" :format="() => `${storageMetrics.usagePercentage}%`" />
              
              <el-table :data="storageDetails" height="250" size="small" border style="margin-top:16px;">
                <el-table-column prop="dataType" label="数据类型" width="120" />
                <el-table-column prop="usedSpace" label="占用空间" width="100">
                  <template #default="scope">
                    {{ scope.row.usedSpace }} GB
                  </template>
                </el-table-column>
                <el-table-column prop="itemCount" label="项目数量" width="100" />
                <el-table-column prop="avgSize" label="平均大小" width="100">
                  <template #default="scope">
                    {{ scope.row.avgSize }} KB
                  </template>
                </el-table-column>
                <el-table-column prop="growthRate" label="增长率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.growthRate" :format="() => `${scope.row.growthRate}%/天`" size="small" />
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>

            <el-tab-pane label="接口交互统计">
              <el-row :gutter="16" style="margin-bottom:16px;">
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">总调用次数</div>
                    <div class="metric-value">{{ interfaceMetrics.totalCalls }}</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">成功次数</div>
                    <div class="metric-value">{{ interfaceMetrics.successCalls }}</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">失败次数</div>
                    <div class="metric-value">{{ interfaceMetrics.failedCalls }}</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">成功率</div>
                    <div class="metric-value">{{ interfaceMetrics.successRate }}%</div>
                  </div>
                </el-col>
              </el-row>
              
              <el-table :data="interfaceDetails" height="250" size="small" border style="margin-top:16px;">
                <el-table-column prop="apiEndpoint" label="API接口" width="180" />
                <el-table-column prop="method" label="方法" width="80">
                  <template #default="scope">
                    <el-tag :type="getMethodTagType(scope.row.method)" :effect="'dark'">
                      {{ scope.row.method }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="callCount" label="调用次数" width="100" />
                <el-table-column prop="avgResponseTime" label="平均响应时间" width="120">
                  <template #default="scope">
                    {{ scope.row.avgResponseTime }} ms
                  </template>
                </el-table-column>
                <el-table-column prop="successRate" label="成功率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.successRate" :format="() => `${scope.row.successRate}%`" size="small" />
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>

            <el-tab-pane label="备份状态">
              <el-table :data="backupStatus" height="300" size="small" border>
                <el-table-column prop="backupId" label="备份ID" width="120" />
                <el-table-column prop="backupType" label="备份类型" width="100">
                  <template #default="scope">
                    <el-tag :type="getBackupTypeTagType(scope.row.backupType)" :effect="'dark'">
                      {{ scope.row.backupType }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="startTime" label="开始时间" width="150" />
                <el-table-column prop="endTime" label="结束时间" width="150" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="getStatusTagType(scope.row.status)" :effect="'dark'">
                      {{ scope.row.status }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="size" label="大小" width="100">
                  <template #default="scope">
                    {{ scope.row.size }} GB
                  </template>
                </el-table-column>
                <el-table-column prop="action" label="操作" width="100">
                  <template #default="scope">
                    <el-button size="small" @click="restoreBackup(scope.row.backupId)" :disabled="scope.row.status !== '完成'">
                      恢复
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>
          </el-tabs>
        </el-card>

        <!-- 性能指标展示 -->
        <el-card shadow="hover" style="margin-top:12px;">
          <template #header>
            <div class="card-header">
              <span>性能指标</span>
              <el-button size="small" type="primary" text @click="refreshMetrics">刷新</el-button>
            </div>
          </template>
          
          <el-row :gutter="16">
            <el-col :span="6">
              <div class="performance-metric">
                <div class="metric-label">写入速率</div>
                <div class="metric-value">{{ performanceMetrics.writeRate }} 条/秒</div>
                <div class="metric-status" :class="performanceMetrics.writeRateStatus">
                  {{ performanceMetrics.writeRateStatus === 'normal' ? '正常' : '异常' }}
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="performance-metric">
                <div class="metric-label">读取速率</div>
                <div class="metric-value">{{ performanceMetrics.readRate }} 条/秒</div>
                <div class="metric-status" :class="performanceMetrics.readRateStatus">
                  {{ performanceMetrics.readRateStatus === 'normal' ? '正常' : '异常' }}
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="performance-metric">
                <div class="metric-label">响应时间</div>
                <div class="metric-value">{{ performanceMetrics.responseTime }} ms</div>
                <div class="metric-status" :class="performanceMetrics.responseTimeStatus">
                  {{ performanceMetrics.responseTimeStatus === 'normal' ? '正常' : '异常' }}
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="performance-metric">
                <div class="metric-label">并发连接数</div>
                <div class="metric-value">{{ performanceMetrics.concurrentConnections }}</div>
                <div class="metric-status" :class="performanceMetrics.concurrentStatus">
                  {{ performanceMetrics.concurrentStatus === 'normal' ? '正常' : '异常' }}
                </div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'

// 存储配置
const storageConfig = reactive({
  retentionPeriod: 3,
  videoCompression: 'h265',
  videoQuality: 7,
  databaseType: 'timescaledb',
  writePerformanceTarget: 1000,
  backupFrequency: 'daily'
})

// 数据交互配置
const interactionConfig = reactive({
  supportedProtocols: ['restful', 'mqtt'],
  securityMechanism: 'ssl_tls',
  timeout: 30,
  maxConcurrentConnections: 100,
  enableRateLimiting: true
})

// 响应式数据
const activeTab = ref('0')
const isMonitoring = ref(false)
const interfaceStatus = ref('active')
const interfaceStatusText = ref('运行中')

// 存储指标
const storageMetrics = reactive({
  totalCapacity: 10.0,
  usedCapacity: 4.2,
  freeCapacity: 5.8,
  usagePercentage: 42.0
})

// 存储详情
const storageDetails = ref([
  { dataType: '视频数据', usedSpace: 2450, itemCount: 3200, avgSize: 765, growthRate: 15.2 },
  { dataType: '温度数据', usedSpace: 320, itemCount: 1250000, avgSize: 0.26, growthRate: 5.8 },
  { dataType: '压力数据', usedSpace: 210, itemCount: 850000, avgSize: 0.25, growthRate: 4.5 },
  { dataType: '气体数据', usedSpace: 185, itemCount: 720000, avgSize: 0.26, growthRate: 4.2 },
  { dataType: '振动数据', usedSpace: 380, itemCount: 1500000, avgSize: 0.25, growthRate: 6.1 },
  { dataType: '元数据', usedSpace: 155, itemCount: 120000, avgSize: 1.3, growthRate: 2.5 }
])

// 接口指标
const interfaceMetrics = reactive({
  totalCalls: 156800,
  successCalls: 156643,
  failedCalls: 157,
  successRate: 99.9
})

// 接口详情
const interfaceDetails = ref([
  { apiEndpoint: '/api/v1/data/query', method: 'GET', callCount: 85400, avgResponseTime: 25, successRate: 99.95 },
  { apiEndpoint: '/api/v1/data/write', method: 'POST', callCount: 42600, avgResponseTime: 35, successRate: 99.85 },
  { apiEndpoint: '/api/v1/alerts', method: 'GET', callCount: 15200, avgResponseTime: 18, successRate: 99.98 },
  { apiEndpoint: '/api/v1/config', method: 'GET', callCount: 8900, avgResponseTime: 12, successRate: 100.0 },
  { apiEndpoint: '/api/v1/config', method: 'PUT', callCount: 4700, avgResponseTime: 22, successRate: 99.7 }
])

// 备份状态
const backupStatus = ref([
  { backupId: 'BK20231101', backupType: '全量', startTime: '2023-11-01 00:00:00', endTime: '2023-11-01 02:35:21', status: '完成', size: 2.3 },
  { backupId: 'BK20231102', backupType: '增量', startTime: '2023-11-02 00:00:00', endTime: '2023-11-02 00:45:32', status: '完成', size: 0.45 },
  { backupId: 'BK20231103', backupType: '增量', startTime: '2023-11-03 00:00:00', endTime: '2023-11-03 00:38:12', status: '完成', size: 0.38 },
  { backupId: 'BK20231104', backupType: '增量', startTime: '2023-11-04 00:00:00', endTime: '2023-11-04 00:42:54', status: '完成', size: 0.42 },
  { backupId: 'BK20231105', backupType: '增量', startTime: '2023-11-05 00:00:00', endTime: '2023-11-05 00:40:18', status: '完成', size: 0.40 },
  { backupId: 'BK20231106', backupType: '增量', startTime: '2023-11-06 00:00:00', endTime: '2023-11-06 00:41:35', status: '完成', size: 0.41 },
  { backupId: 'BK20231107', backupType: '增量', startTime: '2023-11-07 00:00:00', endTime: '2023-11-07 00:39:22', status: '完成', size: 0.39 },
  { backupId: 'BK20231108', backupType: '全量', startTime: '2023-11-08 00:00:00', endTime: '2023-11-08 02:40:15', status: '完成', size: 2.4 },
  { backupId: 'BK20231109', backupType: '增量', startTime: '2023-11-09 00:00:00', endTime: '2023-11-09 00:43:47', status: '完成', size: 0.43 },
  { backupId: 'BK20231110', backupType: '增量', startTime: '2023-11-10 00:00:00', endTime: null, status: '进行中', size: null }
])

// 性能指标
const performanceMetrics = reactive({
  writeRate: 1240,
  writeRateStatus: 'normal',
  readRate: 2850,
  readRateStatus: 'normal',
  responseTime: 28,
  responseTimeStatus: 'normal',
  concurrentConnections: 45,
  concurrentStatus: 'normal'
})

// 方法
function resetStorageConfig() {
  Object.assign(storageConfig, {
    retentionPeriod: 3,
    videoCompression: 'h265',
    videoQuality: 7,
    databaseType: 'timescaledb',
    writePerformanceTarget: 1000,
    backupFrequency: 'daily'
  })
}

function applyStorageConfig() {
}

function saveStorageConfig() {
}

function loadStorageConfig() {
}

function applyInteractionConfig() {
}

function saveInteractionConfig() {
}

function loadInteractionConfig() {
}

function openApiDocs() {
}

function startMonitoring() {
  isMonitoring.value = true
}

function stopMonitoring() {
  isMonitoring.value = false
}

function refreshMetrics() {
}

function restoreBackup(backupId) {
}

// 获取方法标签类型
function getMethodTagType(method) {
  switch (method) {
    case 'GET':
      return 'primary'
    case 'POST':
      return 'success'
    case 'PUT':
      return 'warning'
    case 'DELETE':
      return 'danger'
    default:
      return 'info'
  }
}

// 获取备份类型标签类型
function getBackupTypeTagType(type) {
  return type === '全量' ? 'primary' : 'success'
}

// 获取状态标签类型
function getStatusTagType(status) {
  switch (status) {
    case '完成':
      return 'success'
    case '进行中':
      return 'warning'
    case '失败':
      return 'danger'
    default:
      return 'info'
  }
}

// 生命周期
onMounted(() => {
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

.operation-buttons {
  display: flex;
  gap: 8px;
  margin-top: 16px;
}

.metric-card {
  background-color: #023c5a;
  padding: 16px;
  border-radius: 8px;
  text-align: center;
}

.metric-title {
  font-size: 14px;
  color: #a3c8e0;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 32px;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 4px;
}

.metric-rate {
  font-size: 14px;
  color: #a3c8e0;
}

.performance-metric {
  text-align: center;
  padding: 16px;
  background-color: #023c5a;
  border-radius: 8px;
}

.metric-label {
  font-size: 14px;
  color: #a3c8e0;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 24px;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 8px;
}

.metric-status {
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 14px;
  display: inline-block;
}

.metric-status.normal {
  background-color: #67c23a;
  color: #ffffff;
}

.metric-status.abnormal {
  background-color: #f56c6c;
  color: #ffffff;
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
:deep(.el-descriptions) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}
:deep(.el-descriptions__table) {
  color: #a3c8e0 !important;
}
:deep(.el-descriptions__label) {
  color: #a3c8e0 !important;
  font-weight: 500;
  background-color: #012136 !important;
  border-color: #024a70 !important;
}
:deep(.el-descriptions__content) {
  color: #a3c8e0 !important;
  background-color: #012136 !important;
  border-color: #024a70 !important;
}
:deep(.el-tab-pane) {
  color: #a3c8e0 !important;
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
</style>