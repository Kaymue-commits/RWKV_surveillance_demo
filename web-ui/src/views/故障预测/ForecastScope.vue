<template>
  <div class="forecast-scope">
    <el-card shadow="hover" class="main-card">
      <template #header>
        <div class="card-header">
          <span>2.2.1 预测范围与周期</span>
        </div>
      </template>
      
      <el-tabs v-model="activeTab">
        <!-- 短期预测 -->
        <el-tab-pane label="短期预测" name="short">
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="预测内容">1 小时内突发性故障（如局部放电激增、油温骤升）</el-descriptions-item>
            <el-descriptions-item label="周期频率">15 分钟 / 次</el-descriptions-item>
            <el-descriptions-item label="提前预警时间">≥10 分钟</el-descriptions-item>
            <el-descriptions-item label="重点监控指标">局部放电量、绕组温度、油位变化率、气体含量突变</el-descriptions-item>
          </el-descriptions>
          
          <!-- 短期预测示例图表 -->
          <div ref="shortChartRef" class="chart" />
        </el-tab-pane>
        
        <!-- 中期预测 -->
        <el-tab-pane label="中期预测" name="mid">
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="预测内容">1~7 天渐进性故障（如油中气体含量升高、绝缘老化）</el-descriptions-item>
            <el-descriptions-item label="周期频率">1 天 / 次</el-descriptions-item>
            <el-descriptions-item label="提前预警时间">≥24 小时</el-descriptions-item>
            <el-descriptions-item label="重点监控指标">油中溶解气体含量趋势、介损值变化、绕组温度曲线</el-descriptions-item>
          </el-descriptions>
          
          <!-- 中期预测示例图表 -->
          <div ref="midChartRef" class="chart" />
        </el-tab-pane>
        
        <!-- 长期预测 -->
        <el-tab-pane label="长期预测" name="long">
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="预测内容">1~3 个月寿命相关故障（如绕组绝缘寿命剩余）</el-descriptions-item>
            <el-descriptions-item label="周期频率">7 天 / 次</el-descriptions-item>
            <el-descriptions-item label="提前预警时间">≥1 个月</el-descriptions-item>
            <el-descriptions-item label="重点监控指标">绝缘老化度、绕组热点温度累积、油质劣化趋势</el-descriptions-item>
          </el-descriptions>
          
          <!-- 长期预测示例图表 -->
          <div ref="longChartRef" class="chart" />
        </el-tab-pane>
      </el-tabs>
      
      <!-- 预测周期对比表格 -->
      <el-card shadow="hover" class="comparison-card">
        <template #header>
          <div class="sub-card-header">
            <span>预测周期对比</span>
          </div>
        </template>
        <el-table :data="forecastComparison" size="small" border>
          <el-table-column prop="period" label="预测周期" width="120" />
          <el-table-column prop="content" label="预测内容" width="300" />
          <el-table-column prop="frequency" label="周期频率" width="120" />
          <el-table-column prop="advanceTime" label="提前预警时间" width="150" />
          <el-table-column prop="accuracy" label="目标准确率" width="120" />
        </el-table>
      </el-card>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const activeTab = ref('short')
const shortChartRef = ref<HTMLDivElement | null>(null)
const midChartRef = ref<HTMLDivElement | null>(null)
const longChartRef = ref<HTMLDivElement | null>(null)

// 预测周期对比数据
const forecastComparison = [
  {
    period: '短期预测',
    content: '1小时内突发性故障',
    frequency: '15分钟/次',
    advanceTime: '≥10分钟',
    accuracy: '≥92%'
  },
  {
    period: '中期预测',
    content: '1~7天渐进性故障',
    frequency: '1天/次',
    advanceTime: '≥24小时',
    accuracy: '≥88%'
  },
  {
    period: '长期预测',
    content: '1~3个月寿命相关故障',
    frequency: '7天/次',
    advanceTime: '≥1个月',
    accuracy: '≥85%'
  }
]

// 初始化图表的方法
const initShortChart = () => {
  if (shortChartRef.value) {
    const chart = echarts.init(shortChartRef.value)
    chart.setOption({
      title: {
        text: '短期预测 - 局部放电趋势',
        left: 'center',
        textStyle: { fontSize: 14 }
      },
      tooltip: {
        trigger: 'axis'
      },
      xAxis: {
        type: 'category',
        data: ['00:00', '00:15', '00:30', '00:45', '01:00', '01:15', '01:30']
      },
      yAxis: {
        type: 'value',
        name: '放电量(pC)'
      },
      series: [{
        type: 'line',
        data: [120, 140, 180, 250, 320, 410, 520],
        smooth: true,
        itemStyle: { color: '#f56c6c' },
        markLine: {
          data: [{ yAxis: 400, name: '预警阈值' }]
        }
      }]
    })
  }
}

const initMidChart = () => {
  if (midChartRef.value) {
    const chart = echarts.init(midChartRef.value)
    chart.setOption({
      title: {
        text: '中期预测 - 油中气体含量趋势',
        left: 'center',
        textStyle: { fontSize: 14 }
      },
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: ['CH₄', 'H₂'],
        bottom: 0
      },
      xAxis: {
        type: 'category',
        data: ['第1天', '第2天', '第3天', '第4天', '第5天', '第6天', '第7天']
      },
      yAxis: {
        type: 'value',
        name: '含量(ppm)'
      },
      series: [
        {
          name: 'CH₄',
          type: 'line',
          data: [35, 42, 48, 55, 63, 72, 85],
          smooth: true,
          itemStyle: { color: '#67c23a' }
        },
        {
          name: 'H₂',
          type: 'line',
          data: [50, 58, 65, 72, 80, 90, 105],
          smooth: true,
          itemStyle: { color: '#409eff' }
        }
      ]
    })
  }
}

const initLongChart = () => {
  if (longChartRef.value) {
    const chart = echarts.init(longChartRef.value)
    chart.setOption({
      title: {
        text: '长期预测 - 绝缘寿命剩余趋势',
        left: 'center',
        textStyle: { fontSize: 14 }
      },
      tooltip: {
        trigger: 'axis'
      },
      xAxis: {
        type: 'category',
        data: ['第1月', '第2月', '第3月']
      },
      yAxis: {
        type: 'value',
        name: '剩余寿命(%)'
      },
      series: [{
        type: 'line',
        data: [92, 85, 78],
        smooth: true,
        itemStyle: { color: '#e6a23c' },
        areaStyle: {},
        markLine: {
          data: [{ yAxis: 80, name: '警戒线' }]
        }
      }]
    })
  }
}

// 监听tab变化，初始化对应的图表
watch(activeTab, (newTab) => {
  setTimeout(() => {
    if (newTab === 'short') {
      initShortChart()
    } else if (newTab === 'mid') {
      initMidChart()
    } else if (newTab === 'long') {
      initLongChart()
    }
  }, 100)
})

onMounted(() => {
  initShortChart()
})
</script>

<style scoped>
.forecast-scope {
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

.sub-card-header {
  font-weight: bold;
}

.chart {
  height: 200px;
  margin-top: 20px;
}

.comparison-card {
  margin-top: 20px;
}
</style>