<template>
  <div class="diagnosis-indicators">
    <el-card shadow="hover" class="main-card">
      <template #header>
        <div class="card-header">
          <span>2.1.2 诊断技术指标</span>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="exportIndicatorsReport">
              <el-icon><Download /></el-icon>
              导出报告
            </el-button>
            <el-button type="info" size="small" @click="showIndicatorSettings">
              <el-icon><Setting /></el-icon>
              指标设置
            </el-button>
          </div>
        </div>
      </template>
      
      <!-- 指标评估概览 -->
      <el-row :gutter="12" style="margin-bottom: 20px;">
        <!-- 准确率指标 -->
        <el-col :span="8">
          <el-card shadow="hover" class="indicator-card">
            <template #header>
              <div class="sub-card-header">
                <span>准确率要求</span>
                <el-tag :type="accuracyStatus.level" size="small">
                  {{ accuracyStatus.text }}
                </el-tag>
              </div>
            </template>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="单一故障">
                <div class="indicator-with-value">
                  <span class="target-value">≥95%</span>
                  <span class="actual-value" :class="getAccuracyClass(currentAccuracy.singleFault)">
                    实际: {{ currentAccuracy.singleFault }}%
                  </span>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="复合故障">
                <div class="indicator-with-value">
                  <span class="target-value">≥90%</span>
                  <span class="actual-value" :class="getAccuracyClass(currentAccuracy.complexFault)">
                    实际: {{ currentAccuracy.complexFault }}%
                  </span>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="误判率">
                <div class="indicator-with-value">
                  <span class="target-value">≤1%</span>
                  <span class="actual-value" :class="getErrorRateClass(currentAccuracy.falsePositive)">
                    实际: {{ currentAccuracy.falsePositive }}%
                  </span>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="漏判率">
                <div class="indicator-with-value">
                  <span class="target-value">≤0.5%</span>
                  <span class="actual-value" :class="getErrorRateClass(currentAccuracy.falseNegative)">
                    实际: {{ currentAccuracy.falseNegative }}%
                  </span>
                </div>
              </el-descriptions-item>
            </el-descriptions>
            <!-- 准确率历史趋势 -->
            <div ref="accuracyChartRef" class="chart" />
          </el-card>
        </el-col>
        
        <!-- 时效指标 -->
        <el-col :span="8">
          <el-card shadow="hover" class="indicator-card">
            <template #header>
              <div class="sub-card-header">
                <span>时效要求</span>
                <el-tag :type="timelinessStatus.level" size="small">
                  {{ timelinessStatus.text }}
                </el-tag>
              </div>
            </template>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="实时诊断">
                <div class="indicator-with-value">
                  <span class="target-value">≤100ms</span>
                  <span class="actual-value" :class="getTimelinessClass(currentTimeliness.realtime)">
                    实际: {{ currentTimeliness.realtime }}ms
                  </span>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="离线批量诊断">
                <div class="indicator-with-value">
                  <span class="target-value">≤10秒/千条</span>
                  <span class="actual-value" :class="getTimelinessClass(currentTimeliness.batch)">
                    实际: {{ currentTimeliness.batch.toFixed(1) }}秒/千条
                  </span>
                </div>
              </el-descriptions-item>
            </el-descriptions>
            <!-- 时效模拟图表 -->
            <div ref="timelinessChartRef" class="chart" />
          </el-card>
        </el-col>
        
        <!-- 结果输出要求 -->
        <el-col :span="8">
          <el-card shadow="hover" class="indicator-card">
            <template #header>
              <div class="sub-card-header">
                <span>结果输出要求</span>
                <el-tag :type="outputStatus.level" size="small">
                  {{ outputStatus.text }}
                </el-tag>
              </div>
            </template>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="故障类型">
                <el-checkbox v-model="outputSettings.faultType" disabled>明确标识故障类别</el-checkbox>
              </el-descriptions-item>
              <el-descriptions-item label="关键特征参数">
                <el-checkbox v-model="outputSettings.featureParams" disabled>显示关键异常指标</el-checkbox>
              </el-descriptions-item>
              <el-descriptions-item label="关联数据链接">
                <el-checkbox v-model="outputSettings.relatedData" disabled>提供数据源关联</el-checkbox>
              </el-descriptions-item>
              <el-descriptions-item label="置信度阈值">
                <div class="indicator-with-value">
                  <span class="target-value">{{ thresholdSettings.confidenceThreshold }}% 触发报警</span>
                </div>
              </el-descriptions-item>
            </el-descriptions>
            <!-- 输出质量评估 -->
            <div class="output-quality">
              <div class="quality-item">
                <span>数据完整性:</span>
                <el-progress :percentage="outputQuality.completeness" :format="() => `${outputQuality.completeness}%`" size="small" />
              </div>
              <div class="quality-item">
                <span>准确性:</span>
                <el-progress :percentage="outputQuality.accuracy" :format="() => `${outputQuality.accuracy}%`" size="small" />
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <!-- 诊断结果展示 -->
      <el-card shadow="hover" class="result-card">
        <template #header>
          <div class="sub-card-header">
            <span>诊断结果列表</span>
            <el-select v-model="resultFilter" placeholder="筛选故障类型" style="width: 150px; margin-left: 15px;">
              <el-option label="全部类型" value="all" />
              <el-option label="绝缘老化" value="绝缘老化" />
              <el-option label="低温过热" value="低温过热" />
              <el-option label="套管污闪" value="套管污闪" />
              <el-option label="局部放电" value="局部放电" />
            </el-select>
            <el-button type="info" size="small" @click="refreshResults">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </template>
        <el-table :data="filteredResults" size="small" border>
          <el-table-column prop="faultType" label="故障类型" width="150" />
          <el-table-column prop="timestamp" label="检测时间" width="180" />
          <el-table-column prop="featureParams" label="关键特征参数">
            <template #default="scope">
              <div v-for="param in scope.row.featureParams" :key="param.name">
                <span class="param-name">{{ param.name }}:</span> 
                <span :class="getParamValueClass(param)">{{ param.value }}</span>
                <el-tooltip effect="dark" :content="`正常范围: ${param.normalRange}`" placement="top">
                  <el-icon class="param-hint"><WarningFilled /></el-icon>
                </el-tooltip>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="confidence" label="置信度" width="100">
            <template #default="scope">
              <el-progress 
                :percentage="parseInt(scope.row.confidence)" 
                :format="() => scope.row.confidence"
                :status="getConfidenceStatus(scope.row.confidence)"
              />
            </template>
          </el-table-column>
          <el-table-column prop="severity" label="严重程度" width="100">
            <template #default="scope">
              <el-tag :type="getSeverityType(scope.row.severity)">
                {{ scope.row.severity }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="scope">
              <el-button type="primary" size="small" link @click="showResultDetail(scope.row)">查看详情</el-button>
              <el-button type="info" size="small" link @click="exportSingleResult(scope.row)">导出</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
      
      <!-- 历史数据分析 -->
      <el-card shadow="hover" class="history-card" style="margin-top: 20px;">
        <template #header>
          <div class="sub-card-header">
            <span>历史性能分析</span>
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              @change="updateHistoryChart"
              style="width: 300px; margin-left: 15px;"
            />
          </div>
        </template>
        <div ref="historyChartRef" class="history-chart" />
      </el-card>
    </el-card>
    
    <!-- 诊断结果详情对话框 -->
    <el-dialog v-model="detailVisible" :title="`诊断详情: ${selectedResult?.faultType}`" width="800px">
      <div v-if="selectedResult" class="result-detail">
        <!-- 基本信息 -->
        <el-descriptions :column="1" size="small" border>
          <el-descriptions-item label="故障类型">{{ selectedResult.faultType }}</el-descriptions-item>
          <el-descriptions-item label="检测时间">{{ selectedResult.timestamp }}</el-descriptions-item>
          <el-descriptions-item label="置信度">{{ selectedResult.confidence }}</el-descriptions-item>
          <el-descriptions-item label="严重程度">
            <el-tag :type="getSeverityType(selectedResult.severity)">{{ selectedResult.severity }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="诊断系统版本">{{ selectedResult.systemVersion }}</el-descriptions-item>
          <el-descriptions-item label="关联设备">{{ selectedResult.deviceInfo.name }} ({{ selectedResult.deviceInfo.id }})</el-descriptions-item>
        </el-descriptions>
        
        <!-- 关键特征参数 -->
        <div class="detail-section" style="margin-top: 20px;">
          <h4>关键特征参数详情</h4>
          <el-table :data="selectedResult.featureParams" size="small" border>
            <el-table-column prop="name" label="参数名称" width="150" />
            <el-table-column prop="value" label="检测值" width="120">
              <template #default="scope">
                <span :class="getParamValueClass(scope.row)">{{ scope.row.value }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="normalRange" label="正常范围" width="150" />
            <el-table-column prop="unit" label="单位" width="80" />
            <el-table-column prop="description" label="参数描述" />
          </el-table>
        </div>
        
        <!-- 趋势分析 -->
        <div class="detail-section" style="margin-top: 20px;">
          <h4>关键参数趋势分析</h4>
          <div ref="trendChartRef" class="trend-chart" />
        </div>
        
        <!-- 处理建议 -->
        <div class="detail-section" style="margin-top: 20px;">
          <h4>处理建议</h4>
          <el-card shadow="hover" class="suggestion-card">
            <div class="suggestion-content">
              {{ selectedResult.suggestions }}
            </div>
          </el-card>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" @click="exportDetailReport">导出报告</el-button>
      </template>
    </el-dialog>
    
    <!-- 指标设置对话框 -->
    <el-dialog v-model="settingsVisible" title="诊断指标设置" width="600px">
      <el-form :model="thresholdSettings" label-width="150px">
        <el-form-item label="单一故障准确率阈值(%)">
          <el-input-number v-model="thresholdSettings.singleFaultThreshold" :min="80" :max="100" :step="0.1" />
        </el-form-item>
        <el-form-item label="复合故障准确率阈值(%)">
          <el-input-number v-model="thresholdSettings.complexFaultThreshold" :min="70" :max="100" :step="0.1" />
        </el-form-item>
        <el-form-item label="误判率阈值(%)">
          <el-input-number v-model="thresholdSettings.falsePositiveThreshold" :min="0" :max="5" :step="0.01" />
        </el-form-item>
        <el-form-item label="漏判率阈值(%)">
          <el-input-number v-model="thresholdSettings.falseNegativeThreshold" :min="0" :max="3" :step="0.01" />
        </el-form-item>
        <el-form-item label="实时诊断时效阈值(ms)">
          <el-input-number v-model="thresholdSettings.realtimeThreshold" :min="50" :max="500" :step="10" />
        </el-form-item>
        <el-form-item label="批量诊断时效阈值(秒)">
          <el-input-number v-model="thresholdSettings.batchThreshold" :min="5" :max="30" :step="0.5" />
        </el-form-item>
        <el-form-item label="置信度报警阈值(%)">
          <el-input-number v-model="thresholdSettings.confidenceThreshold" :min="60" :max="95" :step="1" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="settingsVisible = false">取消</el-button>
        <el-button type="primary" @click="saveIndicatorSettings">保存设置</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed, watch } from 'vue'
import * as echarts from 'echarts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download, Setting, Refresh, WarningFilled } from '@element-plus/icons-vue'

// 图表引用
const timelinessChartRef = ref<HTMLDivElement | null>(null)
const accuracyChartRef = ref<HTMLDivElement | null>(null)
const historyChartRef = ref<HTMLDivElement | null>(null)
const trendChartRef = ref<HTMLDivElement | null>(null)

// 诊断结果数据
const diagnosisResults = ref([
  {
    id: '1',
    faultType: '绝缘老化',
    timestamp: '2024-01-15 14:30:25',
    featureParams: [
      { name: '油中CO含量', value: '250ppm', normalRange: '<100ppm', unit: 'ppm', description: '绝缘材料分解产物' },
      { name: '油中CO₂含量', value: '3200ppm', normalRange: '<2000ppm', unit: 'ppm', description: '绝缘材料分解产物' },
      { name: '介损值', value: '0.8%', normalRange: '<0.5%', unit: '%', description: '绝缘介质损耗因数' }
    ],
    confidence: '96%',
    severity: '中度',
    systemVersion: 'v2.3.1',
    deviceInfo: { name: '主变压器#1', id: 'T1-220kV-001' },
    suggestions: '建议加强监测，进行油色谱分析，评估绝缘老化程度，考虑安排计划性检修。',
    relatedData: '/data/insulation/2023-06-15'
  },
  {
    id: '2',
    faultType: '低温过热',
    timestamp: '2024-01-15 13:45:10',
    featureParams: [
      { name: '油中CH₄含量', value: '85ppm', normalRange: '<50ppm', unit: 'ppm', description: '过热故障特征气体' },
      { name: '油中C₂H₆含量', value: '45ppm', normalRange: '<30ppm', unit: 'ppm', description: '过热故障特征气体' },
      { name: '热点温度', value: '220℃', normalRange: '<150℃', unit: '℃', description: '设备热点温度监测值' }
    ],
    confidence: '92%',
    severity: '轻度',
    systemVersion: 'v2.3.1',
    deviceInfo: { name: '主变压器#1', id: 'T1-220kV-001' },
    suggestions: '建议检查设备负载情况，确认是否存在过负荷运行，必要时调整负荷分配。',
    relatedData: '/data/thermal/2023-06-15'
  },
  {
    id: '3',
    faultType: '套管污闪',
    timestamp: '2024-01-15 12:10:30',
    featureParams: [
      { name: '表面温差', value: '15℃', normalRange: '<5℃', unit: '℃', description: '套管表面温度差异' },
      { name: '泄漏电流', value: '0.35mA', normalRange: '<0.1mA', unit: 'mA', description: '套管泄漏电流值' }
    ],
    confidence: '88%',
    severity: '重度',
    systemVersion: 'v2.3.1',
    deviceInfo: { name: '主变压器#1', id: 'T1-220kV-001' },
    suggestions: '建议立即安排停电检修，清洁套管表面，检查绝缘状况，必要时更换套管。',
    relatedData: '/data/external/2023-06-15'
  },
  {
    id: '4',
    faultType: '局部放电',
    timestamp: '2024-01-15 10:55:45',
    featureParams: [
      { name: '放电量', value: '1200pC', normalRange: '<500pC', unit: 'pC', description: '局部放电电荷量' },
      { name: '放电次数', value: '35次/分钟', normalRange: '<10次/分钟', unit: '次/分钟', description: '每分钟放电次数' }
    ],
    confidence: '94%',
    severity: '中度',
    systemVersion: 'v2.3.1',
    deviceInfo: { name: '主变压器#2', id: 'T2-220kV-002' },
    suggestions: '建议进行详细的局放检测，定位放电点，评估绝缘状态，考虑安排检修计划。',
    relatedData: '/data/discharge/2023-06-15'
  }
])

// 筛选条件
const resultFilter = ref('all')
const dateRange = ref([])

// 详情和设置对话框状态
const detailVisible = ref(false)
const settingsVisible = ref(false)
const selectedResult = ref(null)

// 当前性能指标
const currentAccuracy = reactive({
  singleFault: 97.2,
  complexFault: 93.5,
  falsePositive: 0.8,
  falseNegative: 0.3
})

const currentTimeliness = reactive({
  realtime: 78,
  batch: 8.5
})

const outputQuality = reactive({
  completeness: 99.2,
  accuracy: 98.5
})

// 指标状态
const accuracyStatus = ref({ level: 'success', text: '达标' })
const timelinessStatus = ref({ level: 'success', text: '达标' })
const outputStatus = ref({ level: 'success', text: '达标' })

// 输出设置
const outputSettings = reactive({
  faultType: true,
  featureParams: true,
  relatedData: true
})

// 阈值设置
const thresholdSettings = reactive({
  singleFaultThreshold: 95,
  complexFaultThreshold: 90,
  falsePositiveThreshold: 1,
  falseNegativeThreshold: 0.5,
  realtimeThreshold: 100,
  batchThreshold: 10,
  confidenceThreshold: 80
})

// 图表实例
let accuracyChart = null
let timelinessChart = null
let historyChart = null
let trendChart = null

// 计算属性：筛选后的结果
const filteredResults = computed(() => {
  if (resultFilter.value === 'all') {
    return diagnosisResults.value
  }
  return diagnosisResults.value.filter(item => item.faultType === resultFilter.value)
})

// 获取准确率样式类
const getAccuracyClass = (value) => {
  if (value >= thresholdSettings.singleFaultThreshold) return 'text-success'
  if (value >= thresholdSettings.singleFaultThreshold - 5) return 'text-warning'
  return 'text-danger'
}

// 获取错误率样式类
const getErrorRateClass = (value) => {
  if (value <= thresholdSettings.falsePositiveThreshold) return 'text-success'
  if (value <= thresholdSettings.falsePositiveThreshold * 1.5) return 'text-warning'
  return 'text-danger'
}

// 获取时效样式类
const getTimelinessClass = (value) => {
  if (value <= thresholdSettings.realtimeThreshold) return 'text-success'
  if (value <= thresholdSettings.realtimeThreshold * 1.5) return 'text-warning'
  return 'text-danger'
}

// 获取参数值样式类
const getParamValueClass = (param) => {
  // 简单的阈值判断逻辑，实际应用中可能需要更复杂的判断
  return 'text-danger' // 默认标记为异常，实际应根据参数值和正常范围进行比较
}

// 获取置信度状态
const getConfidenceStatus = (confidence) => {
  const value = parseInt(confidence)
  if (value >= 95) return 'success'
  if (value >= 85) return 'warning'
  return 'exception'
}

// 获取严重程度类型
const getSeverityType = (severity) => {
  switch (severity) {
    case '轻度': return 'info'
    case '中度': return 'warning'
    case '重度': return 'danger'
    default: return 'primary'
  }
}

// 更新指标状态
const updateIndicatorStatus = () => {
  // 更新准确率状态
  const accuracyOk = currentAccuracy.singleFault >= thresholdSettings.singleFaultThreshold &&
                     currentAccuracy.complexFault >= thresholdSettings.complexFaultThreshold &&
                     currentAccuracy.falsePositive <= thresholdSettings.falsePositiveThreshold &&
                     currentAccuracy.falseNegative <= thresholdSettings.falseNegativeThreshold
  
  accuracyStatus.value = accuracyOk ? 
    { level: 'success', text: '达标' } : 
    { level: 'warning', text: '待优化' }
  
  // 更新时效状态
  const timelinessOk = currentTimeliness.realtime <= thresholdSettings.realtimeThreshold &&
                       currentTimeliness.batch <= thresholdSettings.batchThreshold
  
  timelinessStatus.value = timelinessOk ? 
    { level: 'success', text: '达标' } : 
    { level: 'warning', text: '待优化' }
  
  // 更新输出状态
  const outputOk = outputQuality.completeness >= 95 && outputQuality.accuracy >= 95
  
  outputStatus.value = outputOk ? 
    { level: 'success', text: '达标' } : 
    { level: 'warning', text: '待优化' }
}

// 初始化准确率图表
const initAccuracyChart = () => {
  if (!accuracyChartRef.value) return
  
  accuracyChart = echarts.init(accuracyChartRef.value)
  const option = {
    grid: { left: 10, right: 10, top: 10, bottom: 20 },
    xAxis: {
      type: 'category',
      data: ['单一故障', '复合故障', '误判率', '漏判率']
    },
    yAxis: {
      type: 'value',
      name: '百分比(%)'
    },
    series: [{
      type: 'bar',
      data: [currentAccuracy.singleFault, currentAccuracy.complexFault, currentAccuracy.falsePositive, currentAccuracy.falseNegative],
      itemStyle: {
        color: function(params) {
          const colors = ['#67c23a', '#67c23a', '#409eff', '#409eff']
          return colors[params.dataIndex]
        }
      },
      label: {
        show: true,
        position: 'top',
        formatter: '{c}%'
      }
    }]
  }
  
  accuracyChart.setOption(option)
}

// 初始化时效图表
const initTimelinessChart = () => {
  if (!timelinessChartRef.value) return
  
  timelinessChart = echarts.init(timelinessChartRef.value)
  timelinessChart.setOption({
    grid: { left: 10, right: 10, top: 10, bottom: 20 },
    xAxis: {
      type: 'category',
      data: ['实时1', '实时2', '实时3', '实时4', '批量1000条', '批量5000条']
    },
    yAxis: {
      type: 'value',
      name: '处理时间(ms)'
    },
    series: [{
      type: 'bar',
      data: [45, 62, 58, 73, 8200, 42000],
      itemStyle: {
        color: function(params) {
          return params.dataIndex < 4 ? '#67c23a' : '#f56c6c'
        }
      },
      label: {
        show: true,
        position: 'top',
        formatter: function(params) {
          return params.dataIndex < 4 ? params.value + 'ms' : (params.value / 1000).toFixed(1) + 's'
        }
      }
    }]
  })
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
  
  // 生成过去7天的数据
  const dates = []
  const accuracyData = []
  const timelinessData = []
  
  const now = new Date()
  for (let i = 6; i >= 0; i--) {
    const date = new Date(now.getTime() - i * 24 * 60 * 60 * 1000)
    dates.push(`${date.getMonth() + 1}/${date.getDate()}`)
    accuracyData.push(Math.round((Math.random() * 5 + 93) * 10) / 10)
    timelinessData.push(Math.round((Math.random() * 30 + 60) * 10) / 10)
  }
  
  const option = {
    title: {
      text: '诊断性能历史趋势',
      left: 'center',
      textStyle: {
        color: '#606266'
      }
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['平均准确率(%)', '平均响应时间(ms)'],
      top: 30
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: 80,
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates
    },
    yAxis: [
      {
        type: 'value',
        name: '准确率(%)',
        min: 90,
        max: 100
      },
      {
        type: 'value',
        name: '响应时间(ms)',
        min: 0,
        max: 200
      }
    ],
    series: [
      {
        name: '平均准确率(%)',
        type: 'line',
        data: accuracyData,
        itemStyle: { color: '#67c23a' },
        smooth: true
      },
      {
        name: '平均响应时间(ms)',
        type: 'line',
        data: timelinessData,
        yAxisIndex: 1,
        itemStyle: { color: '#409eff' },
        smooth: true
      }
    ]
  }
  
  historyChart.setOption(option)
}

// 初始化趋势图表（用于详情页面）
const initTrendChart = () => {
  if (!trendChartRef.value || !selectedResult.value) return
  
  trendChart = echarts.init(trendChartRef.value)
  
  // 生成模拟趋势数据
  const hours = []
  const data = []
  const threshold = []
  
  for (let i = 23; i >= 0; i--) {
    hours.push(`${i}:00`)
    data.push(Math.random() * 150 + 100) // 模拟参数值
    threshold.push(100) // 模拟阈值线
  }
  
  const option = {
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['参数值', '阈值']
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: hours
    },
    yAxis: {
      type: 'value',
      name: `${selectedResult.value.featureParams[0].name} (${selectedResult.value.featureParams[0].unit})`
    },
    series: [
      {
        name: '参数值',
        type: 'line',
        data: data,
        itemStyle: { color: '#f56c6c' },
        smooth: true
      },
      {
        name: '阈值',
        type: 'line',
        data: threshold,
        itemStyle: { color: '#409eff' },
        lineStyle: { type: 'dashed' },
        smooth: true
      }
    ]
  }
  
  trendChart.setOption(option)
}

// 显示结果详情
const showResultDetail = (result) => {
  selectedResult.value = { ...result }
  detailVisible.value = true
  
  // 等待对话框渲染完成后初始化图表
  setTimeout(() => {
    initTrendChart()
  }, 100)
}

// 刷新结果
const refreshResults = () => {
  ElMessage('正在刷新诊断结果...')
  // 模拟刷新操作
  setTimeout(() => {
    ElMessage.success('诊断结果已刷新')
  }, 1000)
}

// 显示指标设置
const showIndicatorSettings = () => {
  settingsVisible.value = true
}

// 保存指标设置
const saveIndicatorSettings = () => {
  // 实际应用中应保存到后端
  updateIndicatorStatus()
  ElMessage.success('指标设置已保存')
  settingsVisible.value = false
}

// 导出单个结果
const exportSingleResult = async (result) => {
  try {
    // 模拟导出过程
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    ElMessage.success(`故障 ${result.faultType} 的诊断结果已导出`)
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

// 导出详细报告
const exportDetailReport = async () => {
  if (!selectedResult.value) return
  
  try {
    // 模拟导出过程
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    ElMessage.success('诊断详情报告已导出')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

// 导出指标报告
const exportIndicatorsReport = async () => {
  try {
    // 模拟导出过程
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    ElMessage.success('诊断技术指标报告已导出')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

// 监听窗口大小变化
const handleResize = () => {
  if (accuracyChart) accuracyChart.resize()
  if (timelinessChart) timelinessChart.resize()
  if (historyChart) historyChart.resize()
  if (trendChart) trendChart.resize()
}

// 组件挂载
onMounted(() => {
  updateIndicatorStatus()
  initAccuracyChart()
  initTimelinessChart()
  initHistoryChart()
  
  window.addEventListener('resize', handleResize)
})

// 组件卸载
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  
  if (accuracyChart) accuracyChart.dispose()
  if (timelinessChart) timelinessChart.dispose()
  if (historyChart) historyChart.dispose()
  if (trendChart) trendChart.dispose()
})
</script>

<style scoped>
.diagnosis-indicators {
  padding: 12px;
}

.main-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.sub-card-header {
  font-weight: bold;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.indicator-card {
  height: 300px;
  display: flex;
  flex-direction: column;
}

.chart {
  flex: 1;
  height: 120px;
  margin-top: 10px;
}

.history-chart {
  height: 400px;
}

.trend-chart {
  height: 300px;
}

.indicator-with-value {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.target-value {
  color: #909399;
}

.actual-value {
  font-weight: bold;
}

.output-quality {
  margin-top: 10px;
}

.quality-item {
  margin-bottom: 5px;
}

.quality-item span {
  display: inline-block;
  width: 80px;
}

.param-name {
  font-weight: bold;
  margin-right: 5px;
}

.param-hint {
  margin-left: 5px;
  color: #909399;
}

.result-detail h4 {
  margin-bottom: 10px;
  color: #303133;
}

.suggestion-card {
  border-left: 4px solid #409eff;
}

.suggestion-content {
  white-space: pre-line;
  color: #606266;
}

.text-success {
  color: #67c23a;
}

.text-warning {
  color: #e6a23c;
}

.text-danger {
  color: #f56c6c;
}
</style>