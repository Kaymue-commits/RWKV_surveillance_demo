<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>性能监控与优化</span>
          <div class="header-actions">
            <el-button type="info" size="small" @click="showAlertSettings" style="margin-right: 10px;">
              <el-icon><Setting /></el-icon>
              告警设置
            </el-button>
            <el-button type="primary" size="small" @click="exportReport" :loading="exportLoading">
              <el-icon><Download /></el-icon>
              导出报告
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="performance-monitor">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="实时监控">
            <!-- 告警通知区域 -->
            <div v-if="alerts.length > 0" class="alerts-container">
              <el-alert
                v-for="alert in alerts"
                :key="alert.id"
                :title="alert.title"
                :description="alert.message"
                :type="alert.level === 'warning' ? 'warning' : 'error'"
                :closable="true"
                @close="removeAlert(alert.id)"
                style="margin-bottom: 10px;"
              />
            </div>
            
            <!-- 性能指标概览 -->
            <el-row :gutter="12" class="metrics-grid">
              <el-col :span="6" v-for="metric in metrics" :key="metric.name">
                <el-card shadow="hover" :class="getMetricCardClass(metric)">
                  <div class="metric-title">
                    {{ metric.label }}
                    <el-tag 
                      v-if="metric.status !== 'normal'" 
                      :type="metric.status === 'warning' ? 'warning' : 'danger'"
                      size="small"
                      style="float: right;"
                    >
                      {{ metric.status === 'warning' ? '警告' : '异常' }}
                    </el-tag>
                  </div>
                  <div class="metric-value">{{ metric.value }}{{ metric.unit }}</div>
                  <el-progress 
                    :percentage="metric.percentage" 
                    :format="() => ''" 
                    :status="getMetricStatus(metric)"
                  />
                </el-card>
              </el-col>
            </el-row>
            
            <!-- 图表控制区域 -->
            <div class="chart-controls" style="margin-top: 16px; margin-bottom: 8px;">
              <span>时间范围：</span>
              <el-radio-group v-model="timeRange" @change="updateChartRange">
                <el-radio-button label="hour">最近1小时</el-radio-button>
                <el-radio-button label="day">最近24小时</el-radio-button>
                <el-radio-button label="week">最近7天</el-radio-button>
              </el-radio-group>
              
              <div class="chart-legend" style="margin-left: auto;">
                <span class="legend-item" v-for="item in chartSeries" :key="item.name">
                  <i class="legend-color" :style="{backgroundColor: item.color}"></i>
                  <span>{{ item.name }}</span>
                </span>
              </div>
            </div>
            
            <!-- 性能图表 -->
            <div class="chart-container">
              <div ref="performanceChartRef" class="chart"></div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="推理统计">
            <!-- 统计筛选 -->
            <div class="filter-section">
              <el-date-picker
                v-model="dateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                value-format="YYYY-MM-DD"
                @change="updateInferenceStats"
              />
              <el-select v-model="selectedModel" placeholder="选择模型" style="margin-left: 15px;" @change="updateInferenceStats">
                <el-option label="全部模型" value="all" />
                <el-option v-for="model in availableModels" :key="model" :label="model" :value="model" />
              </el-select>
              <el-button type="primary" size="small" @click="refreshInferenceStats" style="margin-left: 15px;">
                <el-icon><Refresh /></el-icon>
                刷新数据
              </el-button>
            </div>
            
            <!-- 统计表格 -->
            <el-table :data="filteredInferenceStats" style="width: 100%" border>
              <el-table-column prop="modelName" label="模型名称" width="200" />
              <el-table-column prop="totalInferences" label="总推理次数" width="150" />
              <el-table-column prop="avgResponseTime" label="平均响应时间(ms)" width="180">
                <template #default="scope">
                  <span :class="getResponseTimeClass(scope.row.avgResponseTime)">{{ scope.row.avgResponseTime }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="successRate" label="成功率" width="120">
                <template #default="scope">
                  <el-progress 
                    :percentage="scope.row.successRate" 
                    :format="() => `${scope.row.successRate}%`" 
                    size="small"
                    :status="getSuccessRateStatus(scope.row.successRate)"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="qps" label="QPS" width="100" />
              <el-table-column prop="errorCount" label="错误次数" width="100" />
              <el-table-column prop="memoryCost" label="内存消耗(MB)" width="150" />
              <el-table-column prop="lastUpdated" label="最后更新时间" />
              <el-table-column label="操作" width="120" fixed="right">
                <template #default="scope">
                  <el-button type="primary" size="small" text @click="showModelDetail(scope.row)">详情</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
          
          <el-tab-pane label="历史分析">
            <!-- 历史数据查询 -->
            <div class="filter-section">
              <el-date-picker
                v-model="historyDateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                value-format="YYYY-MM-DD"
                @change="queryHistoryData"
              />
              <el-select v-model="historyMetricType" placeholder="选择指标" style="margin-left: 15px;" @change="queryHistoryData">
                <el-option label="CPU使用率" value="cpu" />
                <el-option label="内存使用率" value="memory" />
                <el-option label="GPU使用率" value="gpu" />
                <el-option label="响应时间" value="responseTime" />
                <el-option label="QPS" value="qps" />
              </el-select>
              <el-button type="primary" size="small" @click="queryHistoryData" style="margin-left: 15px;">
                <el-icon><Search /></el-icon>
                查询
              </el-button>
            </div>
            
            <!-- 历史数据图表 -->
            <div class="chart-container" style="height: 400px;">
              <div ref="historyChartRef" class="chart"></div>
            </div>
            
            <!-- 统计概览 -->
            <el-row :gutter="12" style="margin-top: 20px;">
              <el-col :span="6">
                <el-card shadow="hover">
                  <div class="stat-title">平均值</div>
                  <div class="stat-value">{{ historyStats.avg }}{{ getHistoryUnit() }}</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover">
                  <div class="stat-title">最大值</div>
                  <div class="stat-value">{{ historyStats.max }}{{ getHistoryUnit() }}</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover">
                  <div class="stat-title">最小值</div>
                  <div class="stat-value">{{ historyStats.min }}{{ getHistoryUnit() }}</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover">
                  <div class="stat-title">标准差</div>
                  <div class="stat-value">{{ historyStats.std }}{{ getHistoryUnit() }}</div>
                </el-card>
              </el-col>
            </el-row>
          </el-tab-pane>
          
          <el-tab-pane label="性能优化">
            <!-- 优化建议 -->
            <div class="optimization-section">
              <h3>系统优化建议</h3>
              <el-timeline>
                <el-timeline-item
                  v-for="(item, index) in optimizationSuggestions"
                  :key="index"
                  :timestamp="item.timestamp"
                  :type="item.type"
                >
                  <div class="optimization-item">
                    <h4>{{ item.title }}</h4>
                    <p>{{ item.description }}</p>
                    <div class="optimization-actions" v-if="item.actions && item.actions.length > 0">
                      <el-button
                        v-for="action in item.actions"
                        :key="action.name"
                        :type="action.type"
                        size="small"
                        :text="action.textButton"
                        @click="executeOptimizationAction(action.name)"
                      >
                        {{ action.label }}
                      </el-button>
                    </div>
                  </div>
                </el-timeline-item>
              </el-timeline>
            </div>
            
            <!-- 资源配置 -->
            <div class="resource-config" style="margin-top: 30px;">
              <h3>资源配置</h3>
              <el-form :model="resourceConfig" label-width="120px">
                <el-form-item label="批处理大小">
                  <el-slider v-model="resourceConfig.batchSize" :min="1" :max="100" :step="1" />
                  <span class="config-value">{{ resourceConfig.batchSize }}</span>
                </el-form-item>
                <el-form-item label="内存限制(GB)">
                  <el-slider v-model="resourceConfig.memoryLimit" :min="1" :max="64" :step="1" />
                  <span class="config-value">{{ resourceConfig.memoryLimit }}GB</span>
                </el-form-item>
                <el-form-item label="并发请求数">
                  <el-slider v-model="resourceConfig.concurrentRequests" :min="1" :max="200" :step="1" />
                  <span class="config-value">{{ resourceConfig.concurrentRequests }}</span>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="saveResourceConfig">保存配置</el-button>
                  <el-button @click="resetResourceConfig">重置</el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
    
    <!-- 告警设置对话框 -->
    <el-dialog v-model="alertSettingsVisible" title="性能告警设置" width="500px">
      <el-form :model="alertThresholds" label-width="150px">
        <el-form-item label="CPU使用率阈值(%)">
          <el-input-number v-model="alertThresholds.cpu" :min="1" :max="100" :step="1" />
        </el-form-item>
        <el-form-item label="内存使用率阈值(%)">
          <el-input-number v-model="alertThresholds.memory" :min="1" :max="100" :step="1" />
        </el-form-item>
        <el-form-item label="GPU使用率阈值(%)">
          <el-input-number v-model="alertThresholds.gpu" :min="1" :max="100" :step="1" />
        </el-form-item>
        <el-form-item label="响应时间阈值(ms)">
          <el-input-number v-model="alertThresholds.responseTime" :min="1" :max="10000" :step="10" />
        </el-form-item>
        <el-form-item label="错误率阈值(%)">
          <el-input-number v-model="alertThresholds.errorRate" :min="0.1" :max="100" :step="0.1" />
        </el-form-item>
        <el-form-item label="告警持续时间(秒)">
          <el-input-number v-model="alertThresholds.duration" :min="1" :max="300" :step="1" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="alertSettingsVisible = false">取消</el-button>
        <el-button type="primary" @click="saveAlertSettings">保存设置</el-button>
      </template>
    </el-dialog>
    
    <!-- 模型详情对话框 -->
    <el-dialog v-model="modelDetailVisible" :title="`模型详情: ${selectedModelDetail?.modelName}`" width="700px">
      <div v-if="selectedModelDetail" class="model-detail">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="模型名称">{{ selectedModelDetail.modelName }}</el-descriptions-item>
          <el-descriptions-item label="总推理次数">{{ selectedModelDetail.totalInferences }}</el-descriptions-item>
          <el-descriptions-item label="平均响应时间">{{ selectedModelDetail.avgResponseTime }}ms</el-descriptions-item>
          <el-descriptions-item label="成功率">{{ selectedModelDetail.successRate }}%</el-descriptions-item>
          <el-descriptions-item label="QPS">{{ selectedModelDetail.qps }}</el-descriptions-item>
          <el-descriptions-item label="错误次数">{{ selectedModelDetail.errorCount }}</el-descriptions-item>
          <el-descriptions-item label="内存消耗">{{ selectedModelDetail.memoryCost }}MB</el-descriptions-item>
          <el-descriptions-item label="最后更新时间">{{ selectedModelDetail.lastUpdated }}</el-descriptions-item>
          <el-descriptions-item label="资源利用率">
            <div class="resource-utilization">
              <el-progress type="circle" :percentage="selectedModelDetail.cpuUtilization" :format="() => `CPU ${selectedModelDetail.cpuUtilization}%`" style="width: 80px;" />
              <el-progress type="circle" :percentage="selectedModelDetail.memoryUtilization" :format="() => `内存 ${selectedModelDetail.memoryUtilization}%`" style="width: 80px;" />
              <el-progress type="circle" :percentage="selectedModelDetail.gpuUtilization" :format="() => `GPU ${selectedModelDetail.gpuUtilization}%`" style="width: 80px;" />
            </div>
          </el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button @click="modelDetailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, computed, watch } from 'vue'
import * as echarts from 'echarts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Setting, Download, Refresh, Search } from '@element-plus/icons-vue'

// 标签页状态
const activeTab = ref('实时监控')

// 性能指标数据
const metrics = reactive([
  { name: 'cpu', label: 'CPU使用率', value: 0, unit: '%', percentage: 0, status: 'normal' },
  { name: 'memory', label: '内存使用', value: 0, unit: '%', percentage: 0, status: 'normal' },
  { name: 'gpu', label: 'GPU使用率', value: 0, unit: '%', percentage: 0, status: 'normal' },
  { name: 'diskIo', label: '磁盘I/O', value: 0, unit: 'MB/s', percentage: 0, status: 'normal' },
  { name: 'network', label: '网络流量', value: 0, unit: 'MB/s', percentage: 0, status: 'normal' },
  { name: 'responseTime', label: '平均响应时间', value: 0, unit: 'ms', percentage: 0, status: 'normal' },
  { name: 'errorRate', label: '错误率', value: 0, unit: '%', percentage: 0, status: 'normal' },
  { name: 'qps', label: 'QPS', value: 0, unit: '', percentage: 0, status: 'normal' }
])

// 图表引用
const performanceChartRef = ref(null)
const historyChartRef = ref(null)

// 图表相关配置
const timeRange = ref('day')
const chartSeries = ref([
  { name: 'CPU使用率', color: '#67c23a' },
  { name: '内存使用率', color: '#e6a23c' },
  { name: 'GPU使用率', color: '#409eff' },
  { name: '响应时间', color: '#f56c6c' }
])

// 推理统计数据
const inferenceStats = ref([
  {
    modelName: 'RWKV-v7.00',
    totalInferences: 12580,
    avgResponseTime: 156,
    successRate: 99.8,
    qps: 28,
    errorCount: 25,
    memoryCost: 2450,
    cpuUtilization: 45,
    memoryUtilization: 68,
    gpuUtilization: 72,
    lastUpdated: '2024-01-15 16:30:00'
  },
  {
    modelName: 'YOLOv8',
    totalInferences: 23456,
    avgResponseTime: 89,
    successRate: 99.9,
    qps: 45,
    errorCount: 23,
    memoryCost: 1820,
    cpuUtilization: 38,
    memoryUtilization: 52,
    gpuUtilization: 85,
    lastUpdated: '2024-01-15 16:30:00'
  },
  {
    modelName: 'ResNet-50',
    totalInferences: 8920,
    avgResponseTime: 65,
    successRate: 99.7,
    qps: 32,
    errorCount: 27,
    memoryCost: 1250,
    cpuUtilization: 32,
    memoryUtilization: 45,
    gpuUtilization: 65,
    lastUpdated: '2024-01-15 16:30:00'
  }
])

// 可筛选的模型列表
const availableModels = computed(() => {
  return inferenceStats.value.map(stat => stat.modelName)
})

// 筛选条件
const dateRange = ref([])
const selectedModel = ref('all')
const historyDateRange = ref([])
const historyMetricType = ref('cpu')

// 告警相关
const alerts = ref([])
const alertThresholds = reactive({
  cpu: 80,
  memory: 85,
  gpu: 90,
  responseTime: 500,
  errorRate: 2.0,
  duration: 30
})
const alertSettingsVisible = ref(false)

// 报告导出状态
const exportLoading = ref(false)

// 模型详情
const modelDetailVisible = ref(false)
const selectedModelDetail = ref(null)

// 资源配置
const resourceConfig = reactive({
  batchSize: 16,
  memoryLimit: 16,
  concurrentRequests: 100
})

// 历史统计数据
const historyStats = reactive({
  avg: 0,
  max: 0,
  min: 0,
  std: 0
})

// 优化建议
const optimizationSuggestions = ref([
  {
    title: '内存使用优化建议',
    description: '当前内存使用率较高，建议增加批处理大小以提高内存利用率，并优化模型加载策略。',
    timestamp: '2024-01-15 14:30:00',
    type: 'warning',
    actions: [
      { name: 'increase_batch', label: '增加批处理大小', type: 'primary', textButton: false },
      { name: 'optimize_loading', label: '优化加载策略', type: 'info', textButton: true }
    ]
  },
  {
    title: '响应时间优化',
    description: 'RWKV模型响应时间偏高，建议检查GPU利用率并考虑使用模型量化技术降低延迟。',
    timestamp: '2024-01-15 10:15:00',
    type: 'warning',
    actions: [
      { name: 'quantize_model', label: '模型量化', type: 'primary', textButton: false }
    ]
  },
  {
    title: '系统资源配置最佳实践',
    description: '根据当前负载情况，建议调整并发请求数为100，内存限制为16GB以获得最佳性能。',
    timestamp: '2024-01-14 16:45:00',
    type: 'success',
    actions: []
  }
])

// 图表和定时器引用
let performanceChart = null
let historyChart = null
let interval = null
let alertCheckInterval = null

// 计算属性：筛选后的推理统计数据
const filteredInferenceStats = computed(() => {
  let result = [...inferenceStats.value]
  
  // 按模型筛选
  if (selectedModel.value !== 'all') {
    result = result.filter(stat => stat.modelName === selectedModel.value)
  }
  
  // 这里可以添加按日期范围筛选的逻辑
  
  return result
})

// 获取指标卡片样式类
const getMetricCardClass = (metric) => {
  return {
    'metric-card-warning': metric.status === 'warning',
    'metric-card-danger': metric.status === 'danger'
  }
}

// 获取指标状态
const getMetricStatus = (metric) => {
  if (metric.status === 'danger') return 'exception'
  if (metric.status === 'warning') return 'warning'
  return 'success'
}

// 获取响应时间样式
const getResponseTimeClass = (time) => {
  if (time > 500) return 'text-danger'
  if (time > 200) return 'text-warning'
  return 'text-success'
}

// 获取成功率状态
const getSuccessRateStatus = (rate) => {
  if (rate < 95) return 'exception'
  if (rate < 99) return 'warning'
  return 'success'
}

// 获取历史数据单位
const getHistoryUnit = () => {
  switch (historyMetricType.value) {
    case 'cpu':
    case 'memory':
    case 'gpu':
      return '%'
    case 'responseTime':
      return 'ms'
    case 'qps':
      return ''
    default:
      return ''
  }
}

// 更新性能指标数据
const updateMetrics = () => {
  // 模拟性能数据变化
  metrics.forEach(metric => {
    switch (metric.name) {
      case 'cpu':
        metric.value = Math.floor(Math.random() * 30) + 20
        metric.percentage = metric.value
        break
      case 'memory':
        metric.value = Math.floor(Math.random() * 25) + 45
        metric.percentage = metric.value
        break
      case 'gpu':
        metric.value = Math.floor(Math.random() * 40) + 30
        metric.percentage = metric.value
        break
      case 'diskIo':
        metric.value = Math.round((Math.random() * 50 + 10) * 10) / 10
        metric.percentage = Math.min(100, (metric.value / 100) * 100)
        break
      case 'network':
        metric.value = Math.round((Math.random() * 30 + 5) * 10) / 10
        metric.percentage = Math.min(100, (metric.value / 50) * 100)
        break
      case 'responseTime':
        metric.value = Math.floor(Math.random() * 150) + 50
        metric.percentage = Math.min(100, (metric.value / 500) * 100)
        break
      case 'errorRate':
        metric.value = Math.round((Math.random() * 0.5 + 0.1) * 100) / 100
        metric.percentage = Math.min(100, (metric.value / 5) * 100)
        break
      case 'qps':
        metric.value = Math.floor(Math.random() * 30) + 20
        metric.percentage = Math.min(100, (metric.value / 100) * 100)
        break
    }
  })
  
  // 更新图表
  updateChartData()
}

// 初始化性能图表
const initChart = () => {
  if (!performanceChartRef.value) return
  
  performanceChart = echarts.init(performanceChartRef.value)
  updateChartData()
}

// 更新图表数据
const updateChartData = () => {
  if (!performanceChart) return
  
  let xAxisData = []
  let now = new Date()
  
  // 根据时间范围生成x轴数据
  switch (timeRange.value) {
    case 'hour':
      // 最近1小时，每分钟一个点
      xAxisData = Array.from({ length: 60 }, (_, i) => {
        const time = new Date(now.getTime() - (60 - i) * 60 * 1000)
        return `${time.getHours().toString().padStart(2, '0')}:${time.getMinutes().toString().padStart(2, '0')}`
      })
      break
    case 'day':
      // 最近24小时，每小时一个点
      xAxisData = Array.from({ length: 24 }, (_, i) => {
        return `${i}:00`
      })
      break
    case 'week':
      // 最近7天，每天一个点
      xAxisData = Array.from({ length: 7 }, (_, i) => {
        const date = new Date(now.getTime() - (6 - i) * 24 * 60 * 60 * 1000)
        return `${date.getMonth() + 1}/${date.getDate()}`
      })
      break
  }
  
  const seriesData = [
    {
      name: 'CPU使用率',
      type: 'line',
      data: Array.from({ length: xAxisData.length }, () => Math.floor(Math.random() * 30) + 20),
      itemStyle: { color: '#67c23a' }
    },
    {
      name: '内存使用率',
      type: 'line',
      data: Array.from({ length: xAxisData.length }, () => Math.floor(Math.random() * 25) + 45),
      itemStyle: { color: '#e6a23c' }
    },
    {
      name: 'GPU使用率',
      type: 'line',
      data: Array.from({ length: xAxisData.length }, () => Math.floor(Math.random() * 40) + 30),
      itemStyle: { color: '#409eff' }
    },
    {
      name: '响应时间',
      type: 'line',
      data: Array.from({ length: xAxisData.length }, () => Math.floor(Math.random() * 150) + 50),
      itemStyle: { color: '#f56c6c' },
      yAxisIndex: 1 // 使用第二个Y轴
    }
  ]
  
  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: seriesData.map(s => s.name),
      textStyle: {
        color: '#a3c8e0'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: xAxisData,
      axisLabel: {
        color: '#a3c8e0'
      },
      axisLine: {
        lineStyle: {
          color: '#024a70'
        }
      }
    },
    yAxis: [
      {
        type: 'value',
        name: '使用率(%)',
        nameTextStyle: {
          color: '#a3c8e0'
        },
        axisLabel: {
          color: '#a3c8e0'
        },
        axisLine: {
          lineStyle: {
            color: '#024a70'
          }
        },
        splitLine: {
          lineStyle: {
            color: '#024a70',
            type: 'dashed'
          }
        }
      },
      {
        type: 'value',
        name: '响应时间(ms)',
        nameTextStyle: {
          color: '#a3c8e0'
        },
        axisLabel: {
          color: '#a3c8e0'
        },
        axisLine: {
          lineStyle: {
            color: '#024a70'
          }
        },
        splitLine: {
          show: false
        }
      }
    ],
    series: seriesData
  }
  
  performanceChart.setOption(option)
}

// 初始化历史图表
const initHistoryChart = () => {
  if (!historyChartRef.value) return
  
  historyChart = echarts.init(historyChartRef.value)
  updateHistoryChart()
}

// 更新历史图表
const updateHistoryChart = () => {
  if (!historyChart) return
  
  // 生成模拟数据
  const dataLength = historyDateRange.value.length > 0 ? 14 : 24
  let data = []
  let unit = getHistoryUnit()
  let yAxisName = ''
  let color = '#67c23a'
  
  // 根据不同的指标类型生成不同的数据
  switch (historyMetricType.value) {
    case 'cpu':
      data = Array.from({ length: dataLength }, () => Math.floor(Math.random() * 30) + 20)
      yAxisName = 'CPU使用率(%)'
      color = '#67c23a'
      break
    case 'memory':
      data = Array.from({ length: dataLength }, () => Math.floor(Math.random() * 25) + 45)
      yAxisName = '内存使用率(%)'
      color = '#e6a23c'
      break
    case 'gpu':
      data = Array.from({ length: dataLength }, () => Math.floor(Math.random() * 40) + 30)
      yAxisName = 'GPU使用率(%)'
      color = '#409eff'
      break
    case 'responseTime':
      data = Array.from({ length: dataLength }, () => Math.floor(Math.random() * 150) + 50)
      yAxisName = '响应时间(ms)'
      color = '#f56c6c'
      break
    case 'qps':
      data = Array.from({ length: dataLength }, () => Math.floor(Math.random() * 30) + 20)
      yAxisName = 'QPS'
      color = '#909399'
      break
  }
  
  // 计算统计数据
  historyStats.avg = Math.round((data.reduce((sum, val) => sum + val, 0) / data.length) * 100) / 100
  historyStats.max = Math.max(...data)
  historyStats.min = Math.min(...data)
  // 计算标准差
  const avg = historyStats.avg
  const squaredDiffs = data.map(val => Math.pow(val - avg, 2))
  historyStats.std = Math.round(Math.sqrt(squaredDiffs.reduce((sum, val) => sum + val, 0) / data.length) * 100) / 100
  
  // 生成x轴数据
  let xAxisData = []
  let now = new Date()
  
  if (dataLength === 24) {
    // 最近24小时
    xAxisData = Array.from({ length: 24 }, (_, i) => {
      return `${i}:00`
    })
  } else {
    // 最近14天
    xAxisData = Array.from({ length: 14 }, (_, i) => {
      const date = new Date(now.getTime() - (13 - i) * 24 * 60 * 60 * 1000)
      return `${date.getMonth() + 1}/${date.getDate()}`
    })
  }
  
  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        return `${params[0].name}<br/>${params[0].seriesName}: ${params[0].value}${unit}`
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: xAxisData,
      axisLabel: {
        color: '#a3c8e0'
      },
      axisLine: {
        lineStyle: {
          color: '#024a70'
        }
      }
    },
    yAxis: {
      type: 'value',
      name: yAxisName,
      nameTextStyle: {
        color: '#a3c8e0'
      },
      axisLabel: {
        color: '#a3c8e0'
      },
      axisLine: {
        lineStyle: {
          color: '#024a70'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#024a70',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: historyMetricType.value === 'cpu' ? 'CPU使用率' : 
              historyMetricType.value === 'memory' ? '内存使用率' :
              historyMetricType.value === 'gpu' ? 'GPU使用率' :
              historyMetricType.value === 'responseTime' ? '响应时间' : 'QPS',
        type: 'line',
        data: data,
        itemStyle: { color: color },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [{
              offset: 0, color: `${color}40` // 半透明
            }, {
              offset: 1, color: `${color}00` // 透明
            }]
          }
        }
      }
    ]
  }
  
  historyChart.setOption(option)
}

// 更新图表时间范围
const updateChartRange = () => {
  updateChartData()
}

// 更新推理统计
const updateInferenceStats = () => {
  // 实际实现中这里会根据筛选条件从后端获取数据
  ElMessage(`已更新推理统计数据，筛选条件：模型=${selectedModel.value}, 日期范围=${dateRange.value}`)
}

// 刷新推理统计
const refreshInferenceStats = () => {
  // 模拟刷新操作
  ElMessage('正在刷新推理统计数据...')
  setTimeout(() => {
    ElMessage('刷新成功')
  }, 1000)
}

// 查询历史数据
const queryHistoryData = () => {
  // 实际实现中这里会根据查询条件从后端获取历史数据
  updateHistoryChart()
  ElMessage(`查询历史数据：指标=${historyMetricType.value}, 日期范围=${historyDateRange.value}`)
}

// 检查告警条件
const checkAlerts = () => {
  metrics.forEach(metric => {
    let threshold = 100
    let isAlert = false
    
    switch (metric.name) {
      case 'cpu':
        threshold = alertThresholds.cpu
        isAlert = metric.value > threshold
        break
      case 'memory':
        threshold = alertThresholds.memory
        isAlert = metric.value > threshold
        break
      case 'gpu':
        threshold = alertThresholds.gpu
        isAlert = metric.value > threshold
        break
      case 'responseTime':
        threshold = alertThresholds.responseTime
        isAlert = metric.value > threshold
        break
      case 'errorRate':
        threshold = alertThresholds.errorRate
        isAlert = metric.value > threshold
        break
    }
    
    // 更新指标状态
    if (isAlert) {
      metric.status = metric.value > threshold * 1.2 ? 'danger' : 'warning'
      
      // 检查是否需要添加新的告警通知
      const existingAlert = alerts.value.find(a => a.metric === metric.name)
      if (!existingAlert) {
        addAlert(metric.name, metric.label, metric.value, threshold)
      }
    } else {
      metric.status = 'normal'
    }
  })
}

// 添加告警通知
const addAlert = (metric, label, value, threshold) => {
  const alertId = Date.now().toString()
  const level = value > threshold * 1.2 ? 'danger' : 'warning'
  
  alerts.value.push({
    id: alertId,
    metric: metric,
    title: `${label}${level === 'danger' ? '异常' : '警告'}`,
    message: `${label}当前值为 ${value}，已超过设定阈值 ${threshold}`,
    level: level,
    timestamp: new Date().toLocaleString()
  })
  
  // 限制告警数量，最多显示10条
  if (alerts.value.length > 10) {
    alerts.value.shift()
  }
}

// 移除告警通知
const removeAlert = (alertId) => {
  const index = alerts.value.findIndex(a => a.id === alertId)
  if (index !== -1) {
    alerts.value.splice(index, 1)
  }
}

// 显示告警设置对话框
const showAlertSettings = () => {
  alertSettingsVisible.value = true
}

// 保存告警设置
const saveAlertSettings = () => {
  // 实际实现中这里会保存设置到后端
  ElMessage.success('告警设置已保存')
  alertSettingsVisible.value = false
}

// 导出性能报告
const exportReport = async () => {
  exportLoading.value = true
  
  try {
    // 模拟导出过程
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // 生成报告内容
    const reportDate = new Date().toLocaleString()
    const reportContent = `性能监控报告 - ${reportDate}\n\n` +
                        `系统资源:\n` +
                        `- CPU使用率: ${metrics.find(m => m.name === 'cpu').value}%\n` +
                        `- 内存使用率: ${metrics.find(m => m.name === 'memory').value}%\n` +
                        `- GPU使用率: ${metrics.find(m => m.name === 'gpu').value}%\n\n` +
                        `模型性能:\n` +
                        inferenceStats.value.map(m => `- ${m.modelName}: 响应时间 ${m.avgResponseTime}ms, 成功率 ${m.successRate}%`).join('\n')
    
    // 创建下载链接
    const blob = new Blob([reportContent], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `performance-report-${new Date().toISOString().split('T')[0]}.txt`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
    
    ElMessage.success('报告导出成功')
  } catch (error) {
    ElMessage.error('报告导出失败')
  } finally {
    exportLoading.value = false
  }
}

// 显示模型详情
const showModelDetail = (modelData) => {
  selectedModelDetail.value = { ...modelData }
  modelDetailVisible.value = true
}

// 执行优化操作
const executeOptimizationAction = async (actionName) => {
  try {
    await ElMessageBox.confirm(`确定要执行此优化操作吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    // 模拟执行优化操作
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    ElMessage.success(`优化操作 "${actionName}" 执行成功`)
  } catch {
    ElMessage.info('已取消操作')
  }
}

// 保存资源配置
const saveResourceConfig = () => {
  // 实际实现中这里会保存配置到后端
  ElMessage.success('资源配置已保存')
}

// 重置资源配置
const resetResourceConfig = () => {
  resourceConfig.batchSize = 16
  resourceConfig.memoryLimit = 16
  resourceConfig.concurrentRequests = 100
}

// 监听标签页切换，初始化图表
watch(activeTab, (newVal) => {
  if (newVal === '实时监控' && performanceChartRef.value && !performanceChart) {
    initChart()
  }
  if (newVal === '历史分析' && historyChartRef.value && !historyChart) {
    initHistoryChart()
  }
})

// 组件挂载时初始化
onMounted(() => {
  updateMetrics()
  initChart()
  initHistoryChart()
  
  // 设置定时器更新性能指标
  interval = setInterval(updateMetrics, 3000)
  
  // 设置定时器检查告警条件
  alertCheckInterval = setInterval(checkAlerts, 5000)
  
  // 监听窗口大小变化，调整图表大小
  window.addEventListener('resize', () => {
    if (performanceChart) performanceChart.resize()
    if (historyChart) historyChart.resize()
  })
})

// 组件卸载时清理
onUnmounted(() => {
  if (interval) clearInterval(interval)
  if (alertCheckInterval) clearInterval(alertCheckInterval)
  if (performanceChart) performanceChart.dispose()
  if (historyChart) historyChart.dispose()
  
  window.removeEventListener('resize', () => {
    if (performanceChart) performanceChart.resize()
    if (historyChart) historyChart.resize()
  })
})
</script>

<style scoped>
.page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.performance-monitor {
  margin-top: 20px;
}

.metric-title {
  font-size: 14px;
  color: #a3c8e0;
  margin-bottom: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.metric-value {
  font-size: 32px;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 16px;
}

.metrics-grid {
  margin-bottom: 20px;
}

.metric-card-warning {
  border: 1px solid #e6a23c;
}

.metric-card-danger {
  border: 1px solid #f56c6c;
}

.chart-container {
  margin-top: 16px;
  height: 400px;
}

.chart {
  width: 100%;
  height: 100%;
}

.chart-controls {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.chart-legend {
  display: flex;
  gap: 15px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #a3c8e0;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.stat-title {
  font-size: 14px;
  color: #a3c8e0;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #ffffff;
}

.optimization-section {
  margin-bottom: 30px;
}

.optimization-section h3,
.resource-config h3 {
  color: #ffffff;
  margin-bottom: 15px;
}

.optimization-item h4 {
  color: #ffffff;
  margin-bottom: 8px;
}

.optimization-item p {
  color: #a3c8e0;
  margin-bottom: 10px;
}

.optimization-actions {
  display: flex;
  gap: 10px;
}

.config-value {
  margin-left: 10px;
  color: #a3c8e0;
  font-weight: bold;
}

.resource-utilization {
  display: flex;
  gap: 20px;
  margin-top: 10px;
}

.text-danger {
  color: #f56c6c;
}

.text-warning {
  color: #e6a23c;
}

.text-success {
  color: #67c23a;
}

.alerts-container {
  margin-bottom: 16px;
}
</style>