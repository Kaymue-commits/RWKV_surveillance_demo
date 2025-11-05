<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>数据保留策略</span>
          <el-button type="primary" size="small">应用策略</el-button>
        </div>
      </template>
      
      <div class="retention-policy">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="策略配置">
            <el-table :data="retentionPolicies" style="width: 100%" border>
              <el-table-column prop="dataType" label="数据类型" width="200" />
              <el-table-column prop="retentionPeriod" label="保留周期" width="150">
                <template #default="scope">
                  <el-input-number v-model="scope.row.retentionPeriod" :min="1" :max="3650" />
                  <span style="margin-left: 8px;">天</span>
                </template>
              </el-table-column>
              <el-table-column prop="compression" label="压缩方式" width="150">
                <template #default="scope">
                  <el-select v-model="scope.row.compression" placeholder="选择压缩方式">
                    <el-option label="不压缩" value="none" />
                    <el-option label="GZIP" value="gzip" />
                    <el-option label="ZSTD" value="zstd" />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column prop="backupFrequency" label="备份频率" width="150">
                <template #default="scope">
                  <el-select v-model="scope.row.backupFrequency" placeholder="选择备份频率">
                    <el-option label="每天" value="daily" />
                    <el-option label="每周" value="weekly" />
                    <el-option label="每月" value="monthly" />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column prop="enabled" label="启用" width="100">
                <template #default="scope">
                  <el-switch v-model="scope.row.enabled" />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="120">
                <template #default="scope">
                  <el-button size="small" type="primary" text>编辑</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
          
          <el-tab-pane label="存储趋势">
            <div class="chart-container">
              <div ref="trendChartRef" class="chart"></div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const activeTab = ref('策略配置')
const trendChartRef = ref(null)
let chart = null

const retentionPolicies = reactive([
  {
    id: 1,
    dataType: '实时监测数据',
    retentionPeriod: 30,
    compression: 'none',
    backupFrequency: 'daily',
    enabled: true
  },
  {
    id: 2,
    dataType: '设备状态数据',
    retentionPeriod: 90,
    compression: 'gzip',
    backupFrequency: 'daily',
    enabled: true
  },
  {
    id: 3,
    dataType: '红外图像数据',
    retentionPeriod: 365,
    compression: 'zstd',
    backupFrequency: 'weekly',
    enabled: true
  },
  {
    id: 4,
    dataType: '分析报告数据',
    retentionPeriod: 730,
    compression: 'gzip',
    backupFrequency: 'weekly',
    enabled: true
  },
  {
    id: 5,
    dataType: '告警历史数据',
    retentionPeriod: 1095,
    compression: 'zstd',
    backupFrequency: 'monthly',
    enabled: true
  }
])

function initTrendChart() {
  if (!trendChartRef.value) return
  
  chart = echarts.init(trendChartRef.value)
  
  // 生成未来12个月的存储预测数据
  const months = Array.from({ length: 12 }, (_, i) => `${i + 1}月`)
  const currentData = 5376 // 当前总存储量 GB
  const predictedData = months.map((_, i) => {
    // 模拟每月增长10%左右
    return parseFloat((currentData * Math.pow(1.1, i / 3)).toFixed(1))
  })
  
  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      formatter: '{b}: {c} GB'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: months,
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
      name: '存储容量(GB)',
      nameTextStyle: {
        color: '#a3c8e0'
      },
      axisLabel: {
        color: '#a3c8e0',
        formatter: '{value} GB'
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
        name: '存储容量',
        type: 'line',
        smooth: true,
        data: predictedData,
        itemStyle: {
          color: '#409eff'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: 'rgba(64, 158, 255, 0.3)'
              },
              {
                offset: 1,
                color: 'rgba(0, 0, 0, 0)'
              }
            ]
          }
        },
        markLine: {
          data: [
            {
              yAxis: 10000,
              name: '存储上限',
              lineStyle: {
                color: '#f56c6c',
                type: 'dashed'
              },
              label: {
                color: '#f56c6c'
              }
            }
          ]
        }
      }
    ]
  })
}

onMounted(() => {
  initTrendChart()
  
  window.addEventListener('resize', () => {
    if (chart) chart.resize()
  })
})

onUnmounted(() => {
  if (chart) chart.dispose()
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

.retention-policy {
  margin-top: 20px;
}

.chart-container {
  height: 400px;
}

.chart {
  width: 100%;
  height: 100%;
}
</style>