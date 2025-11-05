<template>
  <div class="forecast-indicators">
    <el-card shadow="hover" class="main-card">
      <template #header>
        <div class="card-header">
          <span>2.2.2 预测技术指标</span>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="exportPerformanceReport">
              <el-icon><Download /></el-icon>
              导出报告
            </el-button>
            <el-button type="info" size="small" @click="showForecastConfig">
              <el-icon><Setting /></el-icon>
              预测配置
            </el-button>
          </div>
        </div>
      </template>
      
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
              <el-descriptions-item label="短期预测">
                <div class="indicator-with-value">
                  <span class="target-value">≥92%</span>
                  <span class="actual-value" :class="getAccuracyClass(currentAccuracy.shortTerm)">
                    实际: {{ currentAccuracy.shortTerm }}%
                  </span>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="中期预测">
                <div class="indicator-with-value">
                  <span class="target-value">≥88%</span>
                  <span class="actual-value" :class="getAccuracyClass(currentAccuracy.midTerm)">
                    实际: {{ currentAccuracy.midTerm }}%
                  </span>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="长期预测">
                <div class="indicator-with-value">
                  <span class="target-value">≥85%</span>
                  <span class="actual-value" :class="getAccuracyClass(currentAccuracy.longTerm)">
                    实际: {{ currentAccuracy.longTerm }}%
                  </span>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="预测误差">
                <div class="indicator-with-value">
                  <span class="target-value">≤5%</span>
                  <span class="actual-value" :class="getErrorClass(currentAccuracy.errorRate)">
                    实际: {{ currentAccuracy.errorRate }}%
                  </span>
                </div>
              </el-descriptions-item>
            </el-descriptions>
            <!-- 准确率对比图表 -->
            <div ref="accuracyChartRef" class="chart" />
          </el-card>
        </el-col>
        
        <!-- 模型能力 -->
        <el-col :span="8">
          <el-card shadow="hover" class="indicator-card">
            <template #header>
              <div class="sub-card-header">
                <span>模型能力</span>
                <el-tag :type="modelStatus.level" size="small">
                  {{ modelStatus.text }}
                </el-tag>
              </div>
            </template>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="模型类型">
                <span>{{ modelInfo.modelType }}</span>
                <el-tooltip effect="dark" :content="modelInfo.description" placement="top">
                  <el-icon class="info-icon"><InfoFilled /></el-icon>
                </el-tooltip>
              </el-descriptions-item>
              <el-descriptions-item label="自迭代能力">
                <div class="indicator-with-value">
                  <span class="target-value">每 {{ config.autoUpdateInterval }} 月更新</span>
                  <span class="next-update">下次更新: {{ nextUpdateDate }}</span>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="训练耗时">
                <div class="indicator-with-value">
                  <span class="target-value">≤2 小时/次</span>
                  <span class="actual-value" :class="getTrainingTimeClass(currentTrainingTime)">
                    实际: {{ currentTrainingTime }}小时
                  </span>
                </div>
              </el-descriptions-item>
            </el-descriptions>
            <!-- 模型训练过程模拟 -->
            <div ref="modelChartRef" class="chart" />
          </el-card>
        </el-col>
        
        <!-- 实时预测指标 -->
        <el-col :span="8">
          <el-card shadow="hover" class="indicator-card">
            <template #header>
              <div class="sub-card-header">
                <span>实时预测状态</span>
                <el-tag :type="predictionStatus.level" size="small">
                  {{ predictionStatus.text }}
                </el-tag>
              </div>
            </template>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="预测范围">
                <el-checkbox-group v-model="config.predictionScope" disabled>
                  <el-checkbox label="短期(7天)"></el-checkbox>
                  <el-checkbox label="中期(30天)"></el-checkbox>
                  <el-checkbox label="长期(90天)"></el-checkbox>
                </el-checkbox-group>
              </el-descriptions-item>
              <el-descriptions-item label="预警阈值">
                <div class="thresholds">
                  <div class="threshold-item">
                    <span>低风险:</span>
                    <el-tag type="info">≥{{ config.lowRiskThreshold }}%</el-tag>
                  </div>
                  <div class="threshold-item">
                    <span>中风险:</span>
                    <el-tag type="warning">≥{{ config.mediumRiskThreshold }}%</el-tag>
                  </div>
                  <div class="threshold-item">
                    <span>高风险:</span>
                    <el-tag type="danger">≥{{ config.highRiskThreshold }}%</el-tag>
                  </div>
                </div>
              </el-descriptions-item>
              <el-descriptions-item label="当前预测周期">
                {{ currentPredictionCycle }}
              </el-descriptions-item>
            </el-descriptions>
            <!-- 预测健康度 -->
            <div class="prediction-health">
              <div class="health-item">
                <span>预测健康度:</span>
                <el-progress 
                  :percentage="predictionHealth.healthScore" 
                  :format="() => `${predictionHealth.healthScore}%`"
                  :status="getHealthStatus(predictionHealth.healthScore)"
                />
              </div>
              <div class="health-details">
                <el-tag size="small" class="health-detail-tag">数据完整性: {{ predictionHealth.dataCompleteness }}%</el-tag>
                <el-tag size="small" class="health-detail-tag">模型稳定性: {{ predictionHealth.modelStability }}%</el-tag>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <!-- 综合性能评估 -->
      <el-card shadow="hover" class="performance-card">
        <template #header>
          <div class="sub-card-header">
            <span>综合性能评估</span>
            <el-select v-model="performanceFilter" placeholder="筛选指标类型" style="width: 150px; margin-left: 15px;">
              <el-option label="全部指标" value="all" />
              <el-option label="准确率指标" value="accuracy" />
              <el-option label="性能指标" value="performance" />
            </el-select>
            <el-button type="info" size="small" @click="refreshPerformanceData">
              <el-icon><Refresh /></el-icon>
              刷新数据
            </el-button>
          </div>
        </template>
        <el-table :data="filteredPerformanceData" size="small" border>
          <el-table-column prop="metric" label="评估指标" width="180" />
          <el-table-column prop="target" label="目标值" width="120" />
          <el-table-column prop="current" label="当前值" width="120">
            <template #default="scope">
              <span :class="getPerformanceValueClass(scope.row)">
                {{ scope.row.current }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="trend" label="趋势" width="120">
            <template #default="scope">
              <div class="trend-indicator">
                <el-icon :class="{ 'up-trend': scope.row.trend === 'up', 'down-trend': scope.row.trend === 'down', 'stable-trend': scope.row.trend === 'stable' }">
                  <ArrowUp v-if="scope.row.trend === 'up'" />
                  <ArrowDown v-if="scope.row.trend === 'down'" />
                  <Minus v-if="scope.row.trend === 'stable'" />
                </el-icon>
                <span :class="{ 'trend-positive': isTrendPositive(scope.row), 'trend-negative': !isTrendPositive(scope.row) }">
                  {{ getTrendText(scope.row) }}
                </span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getPerformanceStatusType(scope.row)">
                {{ getPerformanceStatusText(scope.row) }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
      
      <!-- 历史预测分析 -->
      <el-card shadow="hover" class="history-card" style="margin-top: 20px;">
        <template #header>
          <div class="sub-card-header">
            <span>历史预测准确性分析</span>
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
    
    <!-- 预测配置对话框 -->
    <el-dialog v-model="configVisible" title="预测参数配置" width="600px">
      <el-form :model="config" label-width="150px">
        <el-form-item label="预测范围设置">
          <el-checkbox-group v-model="config.predictionScope">
            <el-checkbox label="短期(7天)"></el-checkbox>
            <el-checkbox label="中期(30天)"></el-checkbox>
            <el-checkbox label="长期(90天)"></el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="预警阈值设置">
          <div class="threshold-config">
            <el-form-item label="低风险阈值(%)" class="threshold-item-config">
              <el-input-number v-model="config.lowRiskThreshold" :min="60" :max="80" :step="1" />
            </el-form-item>
            <el-form-item label="中风险阈值(%)" class="threshold-item-config">
              <el-input-number v-model="config.mediumRiskThreshold" :min="40" :max="60" :step="1" />
            </el-form-item>
            <el-form-item label="高风险阈值(%)" class="threshold-item-config">
              <el-input-number v-model="config.highRiskThreshold" :min="20" :max="40" :step="1" />
            </el-form-item>
          </div>
        </el-form-item>
        <el-form-item label="自迭代间隔(月)">
          <el-input-number v-model="config.autoUpdateInterval" :min="1" :max="6" :step="1" />
        </el-form-item>
        <el-form-item label="预测精度偏好">
          <el-radio-group v-model="config.precisionPreference">
            <el-radio label="accuracy">优先准确率</el-radio>
            <el-radio label="speed">优先响应速度</el-radio>
            <el-radio label="balance">平衡模式</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="数据采样频率">
          <el-select v-model="config.dataSamplingFrequency">
            <el-option label="实时" value="realtime" />
            <el-option label="每小时" value="hourly" />
            <el-option label="每天" value="daily" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="configVisible = false">取消</el-button>
        <el-button type="primary" @click="saveForecastConfig">保存配置</el-button>
      </template>
    </el-dialog>
    
    <!-- 预测结果详情对话框 -->
    <el-dialog v-model="forecastDetailVisible" :title="`预测详情: ${selectedForecast?.faultType}`" width="800px">
      <div v-if="selectedForecast" class="forecast-detail">
        <!-- 基本信息 -->
        <el-descriptions :column="1" size="small" border>
          <el-descriptions-item label="预测对象">{{ selectedForecast.faultType }}</el-descriptions-item>
          <el-descriptions-item label="预测时间">{{ selectedForecast.predictionTime }}</el-descriptions-item>
          <el-descriptions-item label="预测范围">{{ selectedForecast.predictionRange }}</el-descriptions-item>
          <el-descriptions-item label="当前风险等级">
            <el-tag :type="getRiskLevelType(selectedForecast.currentRiskLevel)">
              {{ selectedForecast.currentRiskLevel }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="预测准确率">{{ selectedForecast.accuracy }}%</el-descriptions-item>
        </el-descriptions>
        
        <!-- 趋势预测图表 -->
        <div class="detail-section" style="margin-top: 20px;">
          <h4>风险趋势预测</h4>
          <div ref="forecastTrendChartRef" class="trend-chart" />
        </div>
        
        <!-- 关键参数 -->
        <div class="detail-section" style="margin-top: 20px;">
          <h4>关键影响参数</h4>
          <el-table :data="selectedForecast.keyParameters" size="small" border>
            <el-table-column prop="name" label="参数名称" width="150" />
            <el-table-column prop="currentValue" label="当前值" width="120" />
            <el-table-column prop="predictedValue" label="预测值" width="120" />
            <el-table-column prop="impactScore" label="影响权重" width="100">
              <template #default="scope">
                <el-progress :percentage="scope.row.impactScore" :format="() => `${scope.row.impactScore}%`" size="small" />
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <!-- 预测建议 -->
        <div class="detail-section" style="margin-top: 20px;">
          <h4>预测建议</h4>
          <el-card shadow="hover" class="suggestion-card">
            <div class="suggestion-content">
              {{ selectedForecast.suggestions }}
            </div>
          </el-card>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="forecastDetailVisible = false">关闭</el-button>
        <el-button type="primary" @click="exportForecastDetail">导出报告</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { Download, Setting, Refresh, InfoFilled, ArrowUp, ArrowDown, Minus } from '@element-plus/icons-vue'

// 图表引用
const accuracyChartRef = ref<HTMLDivElement | null>(null)
const modelChartRef = ref<HTMLDivElement | null>(null)
const historyChartRef = ref<HTMLDivElement | null>(null)
const forecastTrendChartRef = ref<HTMLDivElement | null>(null)

// 图表实例
let accuracyChart = null
let modelChart = null
let historyChart = null
let forecastTrendChart = null

// 配置对话框状态
const configVisible = ref(false)
const forecastDetailVisible = ref(false)
const selectedForecast = ref(null)

// 筛选条件
const performanceFilter = ref('all')
const dateRange = ref([])

// 当前性能指标
const currentAccuracy = reactive({
  shortTerm: 93.5,
  midTerm: 89.2,
  longTerm: 86.7,
  errorRate: 3.8
})

// 当前训练时间
const currentTrainingTime = ref(1.5)

// 模型信息
const modelInfo = reactive({
  modelType: '注意力机制时序预测模型',
  description: '基于Transformer架构的改进型时序预测模型，针对电力设备故障特点进行优化'
})

// 预测配置
const config = reactive({
  predictionScope: ['短期(7天)', '中期(30天)', '长期(90天)'],
  lowRiskThreshold: 70,
  mediumRiskThreshold: 50,
  highRiskThreshold: 30,
  autoUpdateInterval: 1,
  precisionPreference: 'balance',
  dataSamplingFrequency: 'hourly'
})

// 预测健康度
const predictionHealth = reactive({
  healthScore: 95.2,
  dataCompleteness: 98.5,
  modelStability: 93.7
})

// 指标状态
const accuracyStatus = ref({ level: 'success', text: '达标' })
const modelStatus = ref({ level: 'success', text: '正常' })
const predictionStatus = ref({ level: 'success', text: '正常运行' })

// 当前预测周期
const currentPredictionCycle = ref('2024-01-01 至 2024-03-31')

// 下次更新日期
const nextUpdateDate = ref('2024-02-15')

// 综合性能评估数据
const performanceData = ref([
  { metric: '短期预测准确率', target: '92%', current: '93.5%', trend: 'up', category: 'accuracy', isBetterWhenHigher: true },
  { metric: '中期预测准确率', target: '88%', current: '89.2%', trend: 'up', category: 'accuracy', isBetterWhenHigher: true },
  { metric: '长期预测准确率', target: '85%', current: '86.7%', trend: 'stable', category: 'accuracy', isBetterWhenHigher: true },
  { metric: '预测误差', target: '≤5%', current: '3.8%', trend: 'down', category: 'accuracy', isBetterWhenHigher: false },
  { metric: '模型训练时间', target: '≤2h', current: '1.5h', trend: 'down', category: 'performance', isBetterWhenHigher: false },
  { metric: '预警响应时间', target: '≤5s', current: '3.2s', trend: 'stable', category: 'performance', isBetterWhenHigher: false },
  { metric: '数据处理效率', target: '≥1000条/s', current: '1250条/s', trend: 'up', category: 'performance', isBetterWhenHigher: true },
  { metric: '模型稳定性', target: '≥90%', current: '93.7%', trend: 'up', category: 'performance', isBetterWhenHigher: true }
])

// 历史预测数据
const historicalForecasts = ref([
  {
    id: '1',
    faultType: '绝缘老化风险预测',
    predictionTime: '2024-01-15 10:30:00',
    predictionRange: '90天',
    currentRiskLevel: '低风险',
    accuracy: 94.2,
    keyParameters: [
      { name: '绝缘指数', currentValue: '82%', predictedValue: '75%', impactScore: 85 },
      { name: '温度变化率', currentValue: '2℃/h', predictedValue: '2.5℃/h', impactScore: 65 },
      { name: '负载波动', currentValue: '15%', predictedValue: '20%', impactScore: 70 }
    ],
    suggestions: '建议每两周进行一次绝缘状态检测，重点关注温度变化趋势。当前风险较低，但需保持常规监测。'
  },
  {
    id: '2',
    faultType: '过热故障风险预测',
    predictionTime: '2024-01-14 15:45:00',
    predictionRange: '30天',
    currentRiskLevel: '中风险',
    accuracy: 90.5,
    keyParameters: [
      { name: '热点温度', currentValue: '180℃', predictedValue: '210℃', impactScore: 90 },
      { name: '油色谱H₂含量', currentValue: '120ppm', predictedValue: '150ppm', impactScore: 80 },
      { name: '环境温度', currentValue: '25℃', predictedValue: '28℃', impactScore: 50 }
    ],
    suggestions: '建议增加散热措施，降低设备负载，每周进行两次热点温度监测。预测显示30天后可能进入高风险区域。'
  }
])

// 计算属性：筛选后的性能数据
const filteredPerformanceData = computed(() => {
  if (performanceFilter.value === 'all') {
    return performanceData.value
  }
  return performanceData.value.filter(item => item.category === performanceFilter.value)
})

// 获取准确率样式类
const getAccuracyClass = (value) => {
  if (value >= 92) return 'text-success'
  if (value >= 88) return 'text-warning'
  return 'text-danger'
}

// 获取错误率样式类
const getErrorClass = (value) => {
  if (value <= 3) return 'text-success'
  if (value <= 5) return 'text-warning'
  return 'text-danger'
}

// 获取训练时间样式类
const getTrainingTimeClass = (value) => {
  if (value <= 1.5) return 'text-success'
  if (value <= 2) return 'text-warning'
  return 'text-danger'
}

// 获取健康状态
const getHealthStatus = (score) => {
  if (score >= 90) return 'success'
  if (score >= 70) return 'warning'
  return 'exception'
}

// 获取风险等级类型
const getRiskLevelType = (level) => {
  switch (level) {
    case '低风险': return 'success'
    case '中风险': return 'warning'
    case '高风险': return 'danger'
    default: return 'info'
  }
}

// 获取性能值样式类
const getPerformanceValueClass = (item) => {
  const target = item.target.includes('%') ? parseFloat(item.target.replace('%', '').replace('≤', '')) : 
                 item.target.includes('h') ? parseFloat(item.target.replace('h', '').replace('≤', '')) :
                 parseFloat(item.target.replace(/[^0-9.]/g, ''))
  
  const current = parseFloat(item.current.replace(/[^0-9.]/g, ''))
  
  if (item.isBetterWhenHigher) {
    return current >= target ? 'success' : 'danger'
  } else {
    return current <= target ? 'success' : 'danger'
  }
}

// 判断趋势是否积极
const isTrendPositive = (item) => {
  if (item.isBetterWhenHigher) {
    return item.trend === 'up' || item.trend === 'stable'
  } else {
    return item.trend === 'down' || item.trend === 'stable'
  }
}

// 获取趋势文本
const getTrendText = (item) => {
  const trendTexts = {
    up: '上升',
    down: '下降',
    stable: '稳定'
  }
  return trendTexts[item.trend]
}

// 获取性能状态类型
const getPerformanceStatusType = (item) => {
  const isTargetMet = getPerformanceValueClass(item) === 'success'
  const isPositiveTrend = isTrendPositive(item)
  
  if (isTargetMet && isPositiveTrend) return 'success'
  if (isTargetMet && !isPositiveTrend) return 'warning'
  return 'danger'
}

// 获取性能状态文本
const getPerformanceStatusText = (item) => {
  const isTargetMet = getPerformanceValueClass(item) === 'success'
  return isTargetMet ? '达标' : '待改进'
}

// 更新指标状态
const updateIndicatorStatus = () => {
  // 更新准确率状态
  const accuracyOk = currentAccuracy.shortTerm >= 92 && currentAccuracy.midTerm >= 88 && 
                     currentAccuracy.longTerm >= 85 && currentAccuracy.errorRate <= 5
  accuracyStatus.value = accuracyOk ? 
    { level: 'success', text: '达标' } : 
    { level: 'warning', text: '待优化' }
  
  // 更新模型状态
  const modelOk = currentTrainingTime.value <= 2
  modelStatus.value = modelOk ? 
    { level: 'success', text: '正常' } : 
    { level: 'warning', text: '训练耗时过长' }
  
  // 更新预测状态
  const predictionOk = predictionHealth.healthScore >= 90
  predictionStatus.value = predictionOk ? 
    { level: 'success', text: '正常运行' } : 
    { level: 'warning', text: '需关注' }
}

// 初始化准确率图表
const initAccuracyChart = () => {
  if (!accuracyChartRef.value) return
  
  accuracyChart = echarts.init(accuracyChartRef.value)
  accuracyChart.setOption({
    grid: { left: 10, right: 10, top: 10, bottom: 20 },
    xAxis: {
      type: 'category',
      data: ['短期预测', '中期预测', '长期预测']
    },
    yAxis: {
      type: 'value',
      min: 80,
      max: 100,
      name: '准确率(%)'
    },
    series: [
      {
        name: '目标准确率',
        type: 'bar',
        data: [92, 88, 85],
        itemStyle: { color: '#e6f7ff' },
        stack: 'total'
      },
      {
        name: '实际准确率',
        type: 'bar',
        data: [currentAccuracy.shortTerm, currentAccuracy.midTerm, currentAccuracy.longTerm],
        itemStyle: { color: '#409eff' },
        stack: 'total',
        label: {
          show: true,
          position: 'top',
          formatter: '{c}%'
        }
      }
    ]
  })
}

// 初始化模型训练图表
const initModelChart = () => {
  if (!modelChartRef.value) return
  
  modelChart = echarts.init(modelChartRef.value)
  modelChart.setOption({
    grid: { left: 10, right: 10, top: 10, bottom: 20 },
    xAxis: {
      type: 'category',
      data: ['第1次', '第2次', '第3次', '第4次', '第5次']
    },
    yAxis: {
      type: 'value',
      name: '训练时间(h)'
    },
    series: [
      {
        type: 'line',
        data: [2.3, 2.1, 1.9, 1.7, 1.5],
        smooth: true,
        itemStyle: { color: '#67c23a' },
        markLine: {
          data: [{ yAxis: 2, name: '目标阈值' }]
        },
        label: {
          show: true,
          position: 'top',
          formatter: '{c}h'
        }
      }
    ]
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
  
  // 生成过去30天的预测准确率数据
  const dates = []
  const accuracyData = []
  const errorData = []
  
  const now = new Date()
  for (let i = 29; i >= 0; i--) {
    const date = new Date(now.getTime() - i * 24 * 60 * 60 * 1000)
    dates.push(`${date.getMonth() + 1}/${date.getDate()}`)
    accuracyData.push(Math.round((Math.random() * 5 + 90) * 10) / 10)
    errorData.push(Math.round((Math.random() * 2 + 2.5) * 10) / 10)
  }
  
  const option = {
    title: {
      text: '历史预测准确性趋势',
      left: 'center',
      textStyle: { color: '#606266' }
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['平均准确率(%)', '平均误差(%)'],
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
        min: 85,
        max: 100
      },
      {
        type: 'value',
        name: '误差(%)',
        min: 0,
        max: 10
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
        name: '平均误差(%)',
        type: 'line',
        data: errorData,
        yAxisIndex: 1,
        itemStyle: { color: '#f56c6c' },
        smooth: true
      }
    ]
  }
  
  historyChart.setOption(option)
}

// 初始化预测趋势图表
const initForecastTrendChart = () => {
  if (!forecastTrendChartRef.value || !selectedForecast.value) return
  
  forecastTrendChart = echarts.init(forecastTrendChartRef.value)
  
  // 生成模拟趋势数据
  const days = []
  const riskData = []
  const lowThreshold = []
  const mediumThreshold = []
  const highThreshold = []
  
  for (let i = 0; i <= 90; i += 5) {
    days.push(`${i}天`)
    // 模拟风险指数下降趋势
    riskData.push(Math.max(25, 85 - i * 0.7))
    lowThreshold.push(config.lowRiskThreshold)
    mediumThreshold.push(config.mediumRiskThreshold)
    highThreshold.push(config.highRiskThreshold)
  }
  
  const option = {
    title: {
      text: `${selectedForecast.value.faultType} - 风险趋势预测`,
      left: 'center',
      textStyle: { color: '#606266' }
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['风险指数', '低风险阈值', '中风险阈值', '高风险阈值'],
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
      data: days
    },
    yAxis: {
      type: 'value',
      name: '风险指数(%)',
      min: 0,
      max: 100
    },
    series: [
      {
        name: '风险指数',
        type: 'line',
        data: riskData,
        itemStyle: { color: '#f56c6c' },
        smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(245, 108, 108, 0.3)' },
            { offset: 1, color: 'rgba(245, 108, 108, 0.1)' }
          ])
        }
      },
      {
        name: '低风险阈值',
        type: 'line',
        data: lowThreshold,
        itemStyle: { color: '#67c23a' },
        lineStyle: { type: 'dashed' },
        smooth: true
      },
      {
        name: '中风险阈值',
        type: 'line',
        data: mediumThreshold,
        itemStyle: { color: '#e6a23c' },
        lineStyle: { type: 'dashed' },
        smooth: true
      },
      {
        name: '高风险阈值',
        type: 'line',
        data: highThreshold,
        itemStyle: { color: '#f56c6c' },
        lineStyle: { type: 'dashed' },
        smooth: true
      }
    ]
  }
  
  forecastTrendChart.setOption(option)
}

// 显示预测配置
const showForecastConfig = () => {
  configVisible.value = true
}

// 保存预测配置
const saveForecastConfig = () => {
  // 实际应用中应保存到后端
  ElMessage.success('预测配置已保存')
  configVisible.value = false
}

// 刷新性能数据
const refreshPerformanceData = () => {
  ElMessage('正在刷新性能数据...')
  // 模拟刷新操作
  setTimeout(() => {
    ElMessage.success('性能数据已刷新')
  }, 1000)
}

// 显示预测详情
const showForecastDetail = (forecast) => {
  selectedForecast.value = { ...forecast }
  forecastDetailVisible.value = true
  
  // 等待对话框渲染完成后初始化图表
  setTimeout(() => {
    initForecastTrendChart()
  }, 100)
}

// 导出性能报告
const exportPerformanceReport = async () => {
  try {
    // 模拟导出过程
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    ElMessage.success('预测技术指标报告已导出')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

// 导出预测详情
const exportForecastDetail = async () => {
  if (!selectedForecast.value) return
  
  try {
    // 模拟导出过程
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    ElMessage.success('预测详情报告已导出')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

// 监听窗口大小变化
const handleResize = () => {
  if (accuracyChart) accuracyChart.resize()
  if (modelChart) modelChart.resize()
  if (historyChart) historyChart.resize()
  if (forecastTrendChart) forecastTrendChart.resize()
}

// 组件挂载
onMounted(() => {
  updateIndicatorStatus()
  initAccuracyChart()
  initModelChart()
  initHistoryChart()
  
  window.addEventListener('resize', handleResize)
})

// 组件卸载时清理
const onUnmounted = () => {
  window.removeEventListener('resize', handleResize)
  
  if (accuracyChart) accuracyChart.dispose()
  if (modelChart) modelChart.dispose()
  if (historyChart) historyChart.dispose()
  if (forecastTrendChart) forecastTrendChart.dispose()
}
</script>

<style scoped>
.forecast-indicators {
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
  height: 380px;
  display: flex;
  flex-direction: column;
}

.chart {
  flex: 1;
  height: 150px;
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

.next-update {
  font-size: 12px;
  color: #67c23a;
}

.info-icon {
  margin-left: 5px;
  color: #409eff;
}

.thresholds {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.threshold-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.threshold-config {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.threshold-item-config {
  margin-bottom: 0;
}

.prediction-health {
  margin-top: 15px;
}

.health-item {
  margin-bottom: 10px;
}

.health-details {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.health-detail-tag {
  background-color: #ecf5ff;
  color: #409eff;
  border-color: #d9ecff;
}

.trend-indicator {
  display: flex;
  align-items: center;
  gap: 5px;
}

.up-trend {
  color: #67c23a;
}

.down-trend {
  color: #f56c6c;
}

.stable-trend {
  color: #909399;
}

.trend-positive {
  color: #67c23a;
}

.trend-negative {
  color: #f56c6c;
}

.forecast-detail h4 {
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

.success {
  color: #67c23a;
}

.danger {
  color: #f56c6c;
}
</style>