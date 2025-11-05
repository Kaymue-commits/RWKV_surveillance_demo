<template>
  <div class="page">
    <el-row :gutter="12">
      <!-- 传感器概览卡片 -->
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>实时传感数据总览</span>
              <div class="header-actions">
                <el-button size="small" type="primary" @click="refreshSensorData">刷新数据</el-button>
                <el-select v-model="dataFormat" style="margin-left: 12px; width: 120px">
                  <el-option label="JSON格式" value="json" />
                  <el-option label="XML格式" value="xml" />
                </el-select>
                <el-select v-model="protocolType" style="margin-left: 12px; width: 120px">
                  <el-option label="MQTT协议" value="mqtt" />
                  <el-option label="Modbus协议" value="modbus" />
                </el-select>
              </div>
            </div>
          </template>
          
          <el-row :gutter="16">
            <el-col :span="4">
              <div class="overview-card" :class="overallStatus">
                <div class="overview-icon"><el-icon><WarningFilled /></el-icon></div>
                <div class="overview-label">系统状态</div>
                <div class="overview-value">{{ overallStatusText }}</div>
                <div class="overview-detail">异常数量: {{ anomalyCount }}</div>
              </div>
            </el-col>
            <el-col :span="4">
      <div class="overview-card">
        <div class="overview-icon"><el-icon><Timer /></el-icon></div>
        <div class="overview-label">最后更新</div>
        <div class="overview-value">{{ sensorUpdateTime }}</div>
        <div class="overview-detail">频率: {{ currentUpdateFrequency }}秒</div>
      </div>
    </el-col>
    <el-col :span="4">
      <div class="overview-card" :class="dataQuality.quality_level">
        <div class="overview-icon"><el-icon><PieChart /></el-icon></div>
        <div class="overview-label">数据质量</div>
        <div class="overview-value">{{ (dataQuality.overall_quality * 100).toFixed(1) }}%</div>
        <div class="overview-detail">{{ 
          dataQuality.quality_level === 'excellent' ? '优秀' : 
          dataQuality.quality_level === 'good' ? '良好' : '一般' 
        }}</div>
      </div>
    </el-col>
            <el-col :span="4">
              <div class="overview-card">
                <div class="overview-icon"><el-icon><DataLine /></el-icon></div>
                <div class="overview-label">数据精度</div>
                <div class="overview-value">≤0.1μL/L</div>
                <div class="overview-detail">油中气体检测</div>
              </div>
            </el-col>
            <el-col :span="4">
              <div class="overview-card">
                <div class="overview-icon"><el-icon><Temperature /></el-icon></div>
                <div class="overview-label">最高温度</div>
                <div class="overview-value">{{ maxTemperature }}℃</div>
                <div class="overview-detail">{{ maxTemperatureSource }}</div>
              </div>
            </el-col>
            <el-col :span="4">
              <div class="overview-card">
                <div class="overview-icon"><el-icon><Gas /></el-icon></div>
                <div class="overview-label">SF₆浓度</div>
                <div class="overview-value">{{ sf6Concentration.value }}ppm</div>
                <div class="overview-detail">状态: {{ sf6Concentration.status === 'normal' ? '正常' : '异常' }}</div>
              </div>
            </el-col>
            <el-col :span="4">
              <div class="overview-card">
                <div class="overview-icon"><el-icon><Setting /></el-icon></div>
                <div class="overview-label">数据采集模式</div>
                <div class="overview-value">{{ isHighFrequencyMode ? '高频' : '标准' }}</div>
                <div class="overview-detail">当前采集间隔: {{ currentInterval }}ms</div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>

    <!-- 实时传感器数据监测 -->
    <el-card style="margin-top:12px" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>实时传感器数据详情</span>
          <el-button size="small" type="primary" text @click="toggleAutoRefresh">
            {{ autoRefresh ? '停止自动刷新' : '开启自动刷新' }}
          </el-button>
        </div>
      </template>
      
      <el-tabs v-model="activeSensorTab" type="border-card" style="margin-bottom: 16px;">
        <!-- 油类数据 -->
        <el-tab-pane label="油类数据">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">油中溶解气体</div></template>
                <el-table :data="oilGasData" size="small" border>
                  <el-table-column prop="name" label="组分" width="80" />
                  <el-table-column prop="value" label="浓度(μL/L)" width="100">
                    <template #default="scope">
                      <div :class="{ 'anomaly-value': scope.row.status !== '正常' }">
                        {{ scope.row.value }}
                      </div>
                    </template>
                  </el-table-column>
                  <el-table-column prop="unit" label="单位" width="60" />
                  <el-table-column prop="status" label="状态" width="80">
                    <template #default="scope">
                      <el-tag :type="scope.row.status === '正常' ? 'success' : 'warning'" :effect="'dark'">
                        {{ scope.row.status }}
                      </el-tag>
                    </template>
                  </el-table-column>
                </el-table>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤1小时</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">油位监测</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value" :class="oilLevel.status">
                    {{ oilLevel.value }}%
                  </div>
                  <div class="sensor-label">当前油位</div>
                  <div class="sensor-range">测量范围: 0~100%</div>
                  <div class="sensor-precision">精度: ±1% FS</div>
                  <div class="sensor-status" :class="oilLevel.status">
                    {{ oilLevel.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="signal-type">信号: 4~20mA / RS485</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">油温监测</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value" :class="oilTemperature.status">
                    {{ oilTemperature.value }}℃
                  </div>
                  <div class="sensor-label">当前油温</div>
                  <div class="sensor-range">测量范围: -20℃~100℃</div>
                  <div class="sensor-precision">精度: ±0.5℃</div>
                  <div class="sensor-status" :class="oilTemperature.status">
                    {{ oilTemperature.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤1分钟</span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 气类数据 -->
        <el-tab-pane label="气类数据">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">SF₆气体浓度</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value" :class="sf6Concentration.status">
                    {{ sf6Concentration.value }}ppm
                  </div>
                  <div class="sensor-label">当前浓度</div>
                  <div class="sensor-range">测量范围: 0~1000ppm</div>
                  <div class="sensor-precision">精度: ±5ppm</div>
                  <div class="sensor-status" :class="sf6Concentration.status">
                    {{ sf6Concentration.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤10分钟</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="16">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">环境温湿度</div></template>
                <el-row :gutter="16">
                  <el-col :span="12">
                    <div class="sensor-metric">
                      <div class="sensor-value" :class="environment.temperature.status">
                        {{ environment.temperature.value }}℃
                      </div>
                      <div class="sensor-label">环境温度</div>
                      <div class="sensor-range">测量范围: -40℃~70℃</div>
                      <div class="sensor-precision">精度: ±0.3℃</div>
                      <div class="sensor-status" :class="environment.temperature.status">
                        {{ environment.temperature.status === 'normal' ? '正常' : '异常' }}
                      </div>
                    </div>
                  </el-col>
                  <el-col :span="12">
                    <div class="sensor-metric">
                      <div class="sensor-value" :class="environment.humidity.status">
                        {{ environment.humidity.value }}% RH
                      </div>
                      <div class="sensor-label">环境湿度</div>
                      <div class="sensor-range">测量范围: 0~100% RH</div>
                      <div class="sensor-precision">精度: ±3% RH</div>
                      <div class="sensor-status" :class="environment.humidity.status">
                        {{ environment.humidity.status === 'normal' ? '正常' : '异常' }}
                      </div>
                    </div>
                  </el-col>
                </el-row>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤5分钟</span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 温度数据 -->
        <el-tab-pane label="温度数据">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">绕组温度</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value" :class="windingTemperature.status">
                    {{ windingTemperature.value }}℃
                  </div>
                  <div class="sensor-label">当前温度</div>
                  <div class="sensor-range">测量范围: 0~150℃</div>
                  <div class="sensor-precision">精度: ±1℃</div>
                  <div class="sensor-status" :class="windingTemperature.status">
                    {{ windingTemperature.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="feature">支持历史曲线存储</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">铁芯温度</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value" :class="coreTemperature.status">
                    {{ coreTemperature.value }}℃
                  </div>
                  <div class="sensor-label">当前温度</div>
                  <div class="sensor-range">测量范围: 0~120℃</div>
                  <div class="sensor-precision">精度: ±1℃</div>
                  <div class="sensor-status" :class="coreTemperature.status">
                    {{ coreTemperature.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤1分钟</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">接头温度</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value" :class="jointTemperature.status">
                    {{ jointTemperature.value }}℃
                  </div>
                  <div class="sensor-label">当前温度</div>
                  <div class="sensor-range">测量范围: -20℃~150℃</div>
                  <div class="sensor-precision">精度: ±2℃</div>
                  <div class="sensor-status" :class="jointTemperature.status">
                    {{ jointTemperature.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="feature">支持超温预警配置</span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 压力数据 -->
        <el-tab-pane label="压力数据">
          <el-row :gutter="16">
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">SF₆气室压力</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value" :class="sf6Pressure.status">
                    {{ sf6Pressure.value }}MPa
                  </div>
                  <div class="sensor-label">当前压力</div>
                  <div class="sensor-range">测量范围: 0.1~0.8MPa</div>
                  <div class="sensor-precision">精度: ±0.01MPa</div>
                  <div class="sensor-status" :class="sf6Pressure.status">
                    {{ sf6Pressure.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤10分钟</span>
                </div>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card shadow="always" class="sensor-card">
                <template #header><div class="sensor-header">油压监测</div></template>
                <div class="sensor-metric">
                  <div class="sensor-value" :class="oilPressure.status">
                    {{ oilPressure.value }}MPa
                  </div>
                  <div class="sensor-label">当前压力</div>
                  <div class="sensor-range">测量范围: 0~1.6MPa</div>
                  <div class="sensor-precision">精度: ±0.02MPa</div>
                  <div class="sensor-status" :class="oilPressure.status">
                    {{ oilPressure.status === 'normal' ? '正常' : '异常' }}
                  </div>
                </div>
                <div class="sensor-footer">
                  <span class="update-time">更新时间: {{ sensorUpdateTime }}</span>
                  <span class="update-cycle">更新周期: ≤1分钟</span>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-tab-pane>

        <!-- 异常工况识别 -->
        <el-tab-pane label="异常工况识别">
          <el-card shadow="always">
            <template #header><div class="sensor-header">异常检测结果</div></template>
            <el-table :data="anomalyDetectionResults" size="small" border>
              <el-table-column prop="timestamp" label="检测时间" width="180" />
              <el-table-column prop="type" label="异常类型" width="120" />
              <el-table-column prop="sensor" label="传感器" width="120" />
              <el-table-column prop="value" label="当前值" width="100" />
              <el-table-column prop="threshold" label="阈值" width="100" />
              <el-table-column prop="level" label="严重程度" width="100">
                <template #default="scope">
                  <el-tag :type="getLevelType(scope.row.level)" :effect="'dark'">
                    {{ scope.row.level }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="action" label="已执行操作" />
            </el-table>
            <div class="sensor-footer">
              <span class="update-time">上次检测: {{ lastAnomalyCheckTime }}</span>
              <span class="detection-mode">检测模式: {{ isHighFrequencyMode ? '高频(1秒/次)' : '标准' }}</span>
            </div>
          </el-card>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onBeforeUnmount, computed } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { WarningFilled, Timer, DataLine, Temperature, Setting, PieChart } from '@element-plus/icons-vue'

// 传感器数据相关状态
const activeSensorTab = ref('0')
const sensorUpdateTime = ref('')
const dataFormat = ref('json')
const protocolType = ref('mqtt')
const autoRefresh = ref(true)
const isLoading = ref(false)
const isHighFrequencyMode = ref(false)
const currentInterval = ref(60000) // 默认1分钟
const lastAnomalyCheckTime = ref('')
const anomalies = ref([])
const dataQuality = ref({
  timestamp: '',
  quality_metrics: {},
  overall_quality: 0,
  quality_level: 'good'
})
const windingHistory = ref([])
const windingHistoryDays = ref(7)

// 油类数据
const oilGasData = reactive([
  { name: 'H₂', value: 22.5, unit: 'μL/L', status: '正常' },
  { name: 'CH₄', value: 15.8, unit: 'μL/L', status: '正常' },
  { name: 'C₂H₂', value: 0.3, unit: 'μL/L', status: '正常' },
  { name: 'C₂H₄', value: 8.2, unit: 'μL/L', status: '正常' },
  { name: 'C₂H₆', value: 5.6, unit: 'μL/L', status: '正常' },
  { name: 'CO', value: 45.2, unit: 'μL/L', status: '正常' },
  { name: 'CO₂', value: 120.8, unit: 'μL/L', status: '正常' },
  { name: 'O₂', value: 35.4, unit: 'μL/L', status: '正常' },
  { name: 'N₂', value: 52.1, unit: 'μL/L', status: '正常' },
  { name: 'H₂O', value: 8.7, unit: 'μL/L', status: '正常' },
])

const oilLevel = reactive({ value: 68.5, status: 'normal' })
const oilTemperature = reactive({ value: 42.3, status: 'normal' })

// 气类数据
const sf6Concentration = reactive({ value: 35, status: 'normal' })
const environment = reactive({
  temperature: { value: 25.8, status: 'normal' },
  humidity: { value: 62.3, status: 'normal' }
})

// 温度数据
const windingTemperature = reactive({ value: 58.6, status: 'normal' })
const coreTemperature = reactive({ value: 52.1, status: 'normal' })
const jointTemperature = reactive({ value: 48.3, status: 'normal' })

// 压力数据
const sf6Pressure = reactive({ value: 0.45, status: 'normal' })
const oilPressure = reactive({ value: 0.82, status: 'normal' })

// 异常检测结果
const anomalyDetectionResults = ref([
  // 这里可以放置历史异常记录
])

// 计算属性
const anomalyCount = computed(() => {
  let count = 0
  
  // 检查油类数据
  if (oilLevel.status !== 'normal') count++
  if (oilTemperature.status !== 'normal') count++
  count += oilGasData.filter(gas => gas.status !== '正常').length
  
  // 检查气类数据
  if (sf6Concentration.status !== 'normal') count++
  if (environment.temperature.status !== 'normal') count++
  if (environment.humidity.status !== 'normal') count++
  
  // 检查温度数据
  if (windingTemperature.status !== 'normal') count++
  if (coreTemperature.status !== 'normal') count++
  if (jointTemperature.status !== 'normal') count++
  
  // 检查压力数据
  if (sf6Pressure.status !== 'normal') count++
  if (oilPressure.status !== 'normal') count++
  
  return count
})

const overallStatus = computed(() => {
  return anomalyCount.value > 0 ? 'warning' : 'normal'
})

const overallStatusText = computed(() => {
  return anomalyCount.value > 0 ? '需关注' : '正常'
})

const maxTemperature = computed(() => {
  const temps = [
    oilTemperature.value,
    windingTemperature.value,
    coreTemperature.value,
    jointTemperature.value,
    environment.temperature.value
  ]
  return Math.max(...temps)
})

const maxTemperatureSource = computed(() => {
  const temps = [
    { name: '油温', value: oilTemperature.value },
    { name: '绕组温度', value: windingTemperature.value },
    { name: '铁芯温度', value: coreTemperature.value },
    { name: '接头温度', value: jointTemperature.value },
    { name: '环境温度', value: environment.temperature.value }
  ]
  return temps.reduce((max, current) => current.value > max.value ? current : max, temps[0]).name
})

const currentUpdateFrequency = computed(() => {
  return isHighFrequencyMode.value ? 1 : Math.round(currentInterval.value / 1000)
})

let autoRefreshInterval: number | null = null

// 获取数据质量评估
async function fetchDataQuality() {
  try {
    const response = await axios.get('/api/sensors/quality', {
      baseURL: 'http://localhost:8081'
    })
    dataQuality.value = response.data
  } catch (error) {
    // 使用模拟数据
    dataQuality.value = {
      timestamp: new Date().toISOString(),
      quality_metrics: {
        completeness: 0.98,
        accuracy: 0.96,
        consistency: 0.95,
        timeliness: 0.97
      },
      overall_quality: 0.965,
      quality_level: 'good'
    }
  }
}

// 获取异常记录
async function fetchAnomalies() {
  try {
    const response = await axios.get('/api/sensors/anomalies', {
      baseURL: 'http://localhost:8081'
    })
    // 只使用response.data中的anomalies数组
    if (response.data && response.data.anomalies) {
      anomalyDetectionResults.value = response.data.anomalies
    }
  } catch (error) {
    // 保留现有异常记录，不做处理
  }
}

// 从API获取传感器数据
async function fetchSensorData(dataType = null) {
  try {
    const url = dataType ? `/api/sensors?data_type=${dataType}&format=${dataFormat.value}&protocol=${protocolType.value}` : `/api/sensors?format=${dataFormat.value}&protocol=${protocolType.value}`
    const response = await axios.get(url, {
      baseURL: 'http://localhost:8081'
    })
    
    const data = response.data
    
    // 更新时间戳（精确到毫秒级）
    const now = new Date()
    sensorUpdateTime.value = now.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false
    }) + '.' + now.getMilliseconds().toString().padStart(3, '0')
    
    // 立即获取数据质量和异常信息
    await fetchDataQuality()
    await fetchAnomalies()
    
    // 更新油中溶解气体数据
    if (data.data?.oil_gas) {
      data.data.oil_gas.forEach((gas: any, index: number) => {
        if (oilGasData[index]) {
          oilGasData[index].value = gas.value
          oilGasData[index].status = gas.status
        }
      })
    }
    
    // 更新油位数据
    if (data.data?.oil_level) {
      oilLevel.value = data.data.oil_level.value
      oilLevel.status = data.data.oil_level.status
    }
    
    // 更新油温数据
    if (data.data?.oil_temperature) {
      oilTemperature.value = data.data.oil_temperature.value
      oilTemperature.status = data.data.oil_temperature.status
    }
    
    // 更新SF₆浓度数据
    if (data.data?.sf6_concentration) {
      sf6Concentration.value = data.data.sf6_concentration.value
      sf6Concentration.status = data.data.sf6_concentration.status
    }
    
    // 更新环境温湿度数据
    if (data.data?.environment) {
      if (data.data.environment.temperature) {
        environment.temperature.value = data.data.environment.temperature.value
        environment.temperature.status = data.data.environment.temperature.status
      }
      if (data.data.environment.humidity) {
        environment.humidity.value = data.data.environment.humidity.value
        environment.humidity.status = data.data.environment.humidity.status
      }
    }
    
    // 更新温度数据
    if (data.data?.winding_temperature) {
      windingTemperature.value = data.data.winding_temperature.value
      windingTemperature.status = data.data.winding_temperature.status
    }
    if (data.data?.core_temperature) {
      coreTemperature.value = data.data.core_temperature.value
      coreTemperature.status = data.data.core_temperature.status
    }
    if (data.data?.joint_temperature) {
      jointTemperature.value = data.data.joint_temperature.value
      jointTemperature.status = data.data.joint_temperature.status
    }
    
    // 更新压力数据
    if (data.data?.sf6_pressure) {
      sf6Pressure.value = data.data.sf6_pressure.value
      sf6Pressure.status = data.data.sf6_pressure.status
    }
    if (data.data?.oil_pressure) {
      oilPressure.value = data.data.oil_pressure.value
      oilPressure.status = data.data.oil_pressure.status
    }
    
    // 检查异常并更新异常检测结果
    checkForAnomalies()
    
  } catch (error) {
    // 使用模拟数据
    updateWithMockData()
  }
}

// 模拟数据更新
function updateWithMockData() {
  const now = new Date()
  sensorUpdateTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  }) + '.' + now.getMilliseconds().toString().padStart(3, '0')
  
  // 模拟数据小幅波动
  oilGasData.forEach(gas => {
    gas.value = parseFloat((gas.value + (Math.random() - 0.5) * 0.5).toFixed(1))
    // 模拟随机异常（低概率）
    if (Math.random() < 0.01) {
      gas.status = '异常'
    } else {
      gas.status = '正常'
    }
  })
  
  oilLevel.value = parseFloat((oilLevel.value + (Math.random() - 0.5) * 0.5).toFixed(1))
  oilTemperature.value = parseFloat((oilTemperature.value + (Math.random() - 0.5) * 0.2).toFixed(1))
  sf6Concentration.value = parseFloat((sf6Concentration.value + (Math.random() - 0.5) * 2).toFixed(0))
  environment.temperature.value = parseFloat((environment.temperature.value + (Math.random() - 0.5) * 0.1).toFixed(1))
  environment.humidity.value = parseFloat((environment.humidity.value + (Math.random() - 0.5) * 0.5).toFixed(1))
  windingTemperature.value = parseFloat((windingTemperature.value + (Math.random() - 0.5) * 0.2).toFixed(1))
  coreTemperature.value = parseFloat((coreTemperature.value + (Math.random() - 0.5) * 0.2).toFixed(1))
  jointTemperature.value = parseFloat((jointTemperature.value + (Math.random() - 0.5) * 0.2).toFixed(1))
  sf6Pressure.value = parseFloat((sf6Pressure.value + (Math.random() - 0.5) * 0.01).toFixed(2))
  oilPressure.value = parseFloat((oilPressure.value + (Math.random() - 0.5) * 0.01).toFixed(2))
  
  // 检查异常并更新异常检测结果
  checkForAnomalies()
}

// 检查异常工况
function checkForAnomalies() {
  const now = new Date()
  lastAnomalyCheckTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false
  })
  
  const anomalies = []
  
  // 检查各参数的异常
  if (windingTemperature.value > 100) {
    anomalies.push({
      timestamp: lastAnomalyCheckTime.value,
      type: '温度异常',
      sensor: '绕组温度',
      value: windingTemperature.value,
      threshold: 100,
      level: '高',
      action: '启动高频采集'
    })
    windingTemperature.status = 'abnormal'
    if (!isHighFrequencyMode.value) {
      switchToHighFrequencyMode()
    }
  }
  
  if (sf6Concentration.value > 100) {
    anomalies.push({
      timestamp: lastAnomalyCheckTime.value,
      type: '浓度异常',
      sensor: 'SF₆浓度',
      value: sf6Concentration.value,
      threshold: 100,
      level: '中',
      action: '启动高频采集'
    })
    sf6Concentration.status = 'abnormal'
    if (!isHighFrequencyMode.value) {
      switchToHighFrequencyMode()
    }
  }
  
  // 更多异常检测规则...
  
  // 添加新的异常记录
  if (anomalies.length > 0) {
    anomalies.forEach(anomaly => {
      anomalyDetectionResults.value.unshift(anomaly)
    })
    // 保持最多显示20条记录
    if (anomalyDetectionResults.value.length > 20) {
      anomalyDetectionResults.value = anomalyDetectionResults.value.slice(0, 20)
    }
  }
}

// 切换到高频采集模式
function switchToHighFrequencyMode() {
  isHighFrequencyMode.value = true
  currentInterval.value = 1000 // 1秒
  
  // 清除旧的定时器，设置新的定时器
  if (autoRefreshInterval) {
    clearInterval(autoRefreshInterval)
  }
  if (autoRefresh.value) {
    autoRefreshInterval = window.setInterval(() => {
      refreshSensorData() // 使用refreshSensorData确保所有数据都更新
    }, currentInterval.value)
  }
  
  ElMessage.warning('检测到异常，已自动切换到高频数据采集模式（1秒/次）')
}

// 刷新传感器数据
async function refreshSensorData() {
  isLoading.value = true
  try {
    await fetchSensorData()
    // 注意：fetchSensorData内部已经调用了fetchDataQuality和fetchAnomalies
    // 这里不需要重复调用，避免重复请求
  } catch (error) {
    // 错误已在内部处理
  } finally {
    isLoading.value = false
  }
}

// 切换自动刷新
function toggleAutoRefresh() {
  autoRefresh.value = !autoRefresh.value
  
  if (autoRefresh.value) {
    // 启动自动刷新
    autoRefreshInterval = window.setInterval(() => {
      refreshSensorData() // 使用refreshSensorData确保所有数据都更新
    }, currentInterval.value)
    ElMessage.success('已开启自动刷新')
  } else {
    // 停止自动刷新
    if (autoRefreshInterval) {
      clearInterval(autoRefreshInterval)
      autoRefreshInterval = null
    }
    ElMessage.info('已停止自动刷新')
  }
}

// 切换高频模式
function toggleHighFrequencyMode(enable) {
  isHighFrequencyMode.value = enable
  currentInterval.value = enable ? 1000 : 60000
  
  if (autoRefresh.value) {
    if (autoRefreshInterval) {
      clearInterval(autoRefreshInterval)
    }
    autoRefreshInterval = window.setInterval(() => {
      refreshSensorData() // 使用refreshSensorData确保所有数据都更新
    }, currentInterval.value)
  }
}

// 获取严重程度对应的标签类型
function getLevelType(level: string): string {
  switch(level) {
    case '高': return 'danger'
    case '中': return 'warning'
    case '低': return 'info'
    default: return 'primary'
  }
}

// 生命周期钩子
onMounted(() => {
  // 初始加载数据
  fetchSensorData()
  fetchDataQuality()
  fetchAnomalies()
  
  // 启动自动刷新
  if (autoRefresh.value) {
    autoRefreshInterval = window.setInterval(() => {
      refreshSensorData() // 使用refreshSensorData确保所有数据都更新
    }, currentInterval.value)
  }
})

onBeforeUnmount(() => {
  // 清理定时器
  if (autoRefreshInterval) {
    clearInterval(autoRefreshInterval)
  }
})
</script>

<style scoped>
.page {
  padding: 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
}

/* 数据质量相关样式 */
.quality-card {
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
  transition: all 0.3s;
}

.quality-card.excellent {
  background-color: #f0f9ff;
  border: 1px solid #91d5ff;
}

.quality-card.good {
  background-color: #f6ffed;
  border: 1px solid #b7eb8f;
}

.quality-card.fair {
  background-color: #fff7e6;
  border: 1px solid #ffd591;
}

.quality-title {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
}

.quality-value {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 4px;
}

.quality-level {
  font-size: 16px;
  color: #67c23a;
}

.quality-card.excellent .quality-level {
  color: #1890ff;
}

.quality-card.fair .quality-level {
  color: #e6a23c;
}

.quality-desc {
  font-size: 12px;
  color: #909399;
}

.quality-update-time {
  text-align: right;
  margin-top: 12px;
  font-size: 12px;
  color: #909399;
}

/* 历史数据相关样式 */
.history-controls {
  display: flex;
  justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
}

.history-data {
  padding: 8px 0;
}

.history-summary {
  display: flex;
  gap: 20px;
  margin-bottom: 16px;
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.history-metric {
  display: flex;
  align-items: center;
  gap: 8px;
}

.metric-label {
  font-size: 14px;
  color: #606266;
}

.metric-value {
  font-size: 16px;
  font-weight: bold;
  color: #409eff;
}

.history-table-container {
  max-height: 400px;
  overflow-y: auto;
}

.no-data {
  text-align: center;
  padding: 40px;
  color: #909399;
}

.sensor-card {
  height: 100%;
}

.sensor-header {
  font-weight: bold;
  font-size: 16px;
}

.sensor-metric {
  text-align: center;
  padding: 16px 0;
}

.sensor-value {
  font-size: 32px;
  font-weight: bold;
  margin-bottom: 8px;
  transition: color 0.3s;
}

.sensor-value.normal {
  color: #67C23A;
}

.sensor-value.abnormal {
  color: #F56C6C;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0% { opacity: 1; }
  50% { opacity: 0.7; }
  100% { opacity: 1; }
}

.sensor-label {
  font-size: 14px;
  margin-bottom: 8px;
}

.sensor-range,
.sensor-precision {
  font-size: 12px;
  color: #606266;
  margin-bottom: 4px;
}

.sensor-status {
  margin-top: 8px;
  padding: 4px 8px;
  border-radius: 4px;
  display: inline-block;
}

.sensor-status.normal {
  background-color: #F0F9FF;
  color: #67C23A;
}

.sensor-status.abnormal {
  background-color: #FEF0F0;
  color: #F56C6C;
}

.sensor-footer {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
  margin-top: 12px;
  padding-top: 8px;
  border-top: 1px solid #EBEEF5;
}

.anomaly-value {
  color: #F56C6C;
  font-weight: bold;
}

.overview-card {
  background-color: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
  transition: all 0.3s;
}

.overview-card.warning {
  background-color: #fdf6ec;
  border: 1px solid #fbc490;
}

.overview-icon {
  font-size: 32px;
  margin-bottom: 8px;
  color: #409eff;
}

.overview-card.warning .overview-icon {
  color: #e6a23c;
}

.overview-label {
  font-size: 14px;
  color: #606266;
  margin-bottom: 4px;
}

.overview-value {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 4px;
}

.overview-detail {
  font-size: 12px;
  color: #909399;
}
</style>