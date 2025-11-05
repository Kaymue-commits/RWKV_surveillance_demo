<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>数据分层管理</span>
          <el-button type="primary" size="small">刷新状态</el-button>
        </div>
      </template>
      
      <div class="data-hierarchy">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="分层概览">
            <el-row :gutter="12">
              <el-col :span="6">
                <el-card shadow="hover" class="hierarchy-card hot">
                  <div class="level-label">热数据层</div>
                  <div class="storage-info">
                    <div class="storage-value">{{ hotStorage.used }} / {{ hotStorage.total }} GB</div>
                    <div class="storage-percentage">{{ hotStorage.percentage }}%</div>
                  </div>
                  <el-progress :percentage="hotStorage.percentage" :format="() => ''" status="success" />
                  <div class="data-count">{{ hotStorage.dataCount }} 条数据</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover" class="hierarchy-card warm">
                  <div class="level-label">温数据层</div>
                  <div class="storage-info">
                    <div class="storage-value">{{ warmStorage.used }} / {{ warmStorage.total }} GB</div>
                    <div class="storage-percentage">{{ warmStorage.percentage }}%</div>
                  </div>
                  <el-progress :percentage="warmStorage.percentage" :format="() => ''" status="warning" />
                  <div class="data-count">{{ warmStorage.dataCount }} 条数据</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover" class="hierarchy-card cold">
                  <div class="level-label">冷数据层</div>
                  <div class="storage-info">
                    <div class="storage-value">{{ coldStorage.used }} / {{ coldStorage.total }} GB</div>
                    <div class="storage-percentage">{{ coldStorage.percentage }}%</div>
                  </div>
                  <el-progress :percentage="coldStorage.percentage" :format="() => ''" status="info" />
                  <div class="data-count">{{ coldStorage.dataCount }} 条数据</div>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card shadow="hover" class="hierarchy-card archive">
                  <div class="level-label">归档数据层</div>
                  <div class="storage-info">
                    <div class="storage-value">{{ archiveStorage.used }} / {{ archiveStorage.total }} GB</div>
                    <div class="storage-percentage">{{ archiveStorage.percentage }}%</div>
                  </div>
                  <el-progress :percentage="archiveStorage.percentage" :format="() => ''" status="primary" />
                  <div class="data-count">{{ archiveStorage.dataCount }} 条数据</div>
                </el-card>
              </el-col>
            </el-row>
            
            <div class="chart-container">
              <div ref="storageChartRef" class="chart"></div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="分层策略">
            <el-form :model="hierarchyRules" label-width="150px">
              <el-form-item label="热数据保留时间">
                <el-input-number v-model="hierarchyRules.hotRetentionDays" :min="1" :max="90" />
                <span style="margin-left: 8px;">天</span>
              </el-form-item>
              <el-form-item label="温数据保留时间">
                <el-input-number v-model="hierarchyRules.warmRetentionDays" :min="1" :max="365" />
                <span style="margin-left: 8px;">天</span>
              </el-form-item>
              <el-form-item label="冷数据保留时间">
                <el-input-number v-model="hierarchyRules.coldRetentionDays" :min="1" :max="1095" />
                <span style="margin-left: 8px;">天</span>
              </el-form-item>
              <el-form-item label="数据自动迁移">
                <el-switch v-model="hierarchyRules.autoMigration" active-text="启用" inactive-text="禁用" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary">保存策略</el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const activeTab = ref('分层概览')
const storageChartRef = ref(null)
let chart = null

const hotStorage = reactive({
  used: 256,
  total: 500,
  percentage: 51.2,
  dataCount: '1,258,000'
})

const warmStorage = reactive({
  used: 420,
  total: 1000,
  percentage: 42,
  dataCount: '8,456,700'
})

const coldStorage = reactive({
  used: 1200,
  total: 2000,
  percentage: 60,
  dataCount: '23,456,800'
})

const archiveStorage = reactive({
  used: 3500,
  total: 10000,
  percentage: 35,
  dataCount: '89,123,450'
})

const hierarchyRules = reactive({
  hotRetentionDays: 30,
  warmRetentionDays: 90,
  coldRetentionDays: 365,
  autoMigration: true
})

function initChart() {
  if (!storageChartRef.value) return
  
  chart = echarts.init(storageChartRef.value)
  
  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} GB ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 10,
      textStyle: {
        color: '#a3c8e0'
      }
    },
    series: [
      {
        name: '存储使用',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#012136',
          borderWidth: 2
        },
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: '18',
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: false
        },
        data: [
          { value: hotStorage.used, name: '热数据', itemStyle: { color: '#67c23a' } },
          { value: warmStorage.used, name: '温数据', itemStyle: { color: '#e6a23c' } },
          { value: coldStorage.used, name: '冷数据', itemStyle: { color: '#409eff' } },
          { value: archiveStorage.used, name: '归档数据', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }
  
  chart.setOption(option)
}

onMounted(() => {
  initChart()
  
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

.data-hierarchy {
  margin-top: 20px;
}

.hierarchy-card {
  height: 180px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.hierarchy-card.hot {
  border-top: 3px solid #67c23a;
}

.hierarchy-card.warm {
  border-top: 3px solid #e6a23c;
}

.hierarchy-card.cold {
  border-top: 3px solid #409eff;
}

.hierarchy-card.archive {
  border-top: 3px solid #909399;
}

.level-label {
  font-size: 16px;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 12px;
}

.storage-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.storage-value {
  font-size: 14px;
  color: #a3c8e0;
}

.storage-percentage {
  font-size: 18px;
  font-weight: bold;
  color: #ffffff;
}

.data-count {
  font-size: 12px;
  color: #a3c8e0;
  margin-top: 8px;
}

.chart-container {
  margin-top: 20px;
  height: 400px;
}

.chart {
  width: 100%;
  height: 100%;
}
</style>