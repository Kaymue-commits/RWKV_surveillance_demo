<template>
  <div class="page">
    <el-tabs v-model="tab" type="card">
      <el-tab-pane label="2.3 可视化展示" name="viz">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>故障类型占比（饼图）</template>
              <div ref="pieRef" class="chart" />
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>参数趋势（折线图）</template>
              <div ref="trendRef" class="chart" />
            </el-card>
          </el-col>
        </el-row>
        <el-alert title="页面加载≤3秒" type="success" show-icon style="margin-top:8px" />
      </el-tab-pane>

      <el-tab-pane label="告警与交互" name="alarm">
        <el-card shadow="hover">
          <template #header>多级告警联动</template>
          <el-table :data="alarms" border size="small">
            <el-table-column prop="level" label="等级" width="120" />
            <el-table-column prop="mode" label="方式" width="160" />
            <el-table-column prop="response" label="响应时间" width="160" />
            <el-table-column prop="desc" label="说明" />
          </el-table>
          <div style="margin-top:12px">
            <el-form inline>
              <el-form-item label="人工标记">
                <el-input v-model="manualLabel" placeholder="输入诊断备注，用于模型优化" style="width:320px" />
              </el-form-item>
              <el-form-item label="自定义规则">
                <el-input v-model="customRule" placeholder="如阈值调整" style="width:320px" />
              </el-form-item>
              <el-button type="primary">提交反馈</el-button>
            </el-form>
          </div>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import * as echarts from 'echarts'
import { onMounted, ref } from 'vue'

const tab = ref<'viz'|'alarm'>('viz')
const pieRef = ref<HTMLDivElement | null>(null)
const trendRef = ref<HTMLDivElement | null>(null)

const manualLabel = ref('')
const customRule = ref('温度告警阈值 85°C')

const alarms = [
  { level: '一级', mode: '声光+弹窗', response: '≤1秒', desc: '核心设备温度、压力等严重异常' },
  { level: '二级', mode: '弹窗+消息', response: '≤2秒', desc: '非核心设备或波动型异常' },
]

onMounted(() => {
  if (pieRef.value) {
    const chart = echarts.init(pieRef.value)
    chart.setOption({ series: [{ type: 'pie', radius: '60%', data: [
      { value: 40, name: '正常' },
      { value: 12, name: '一级告警' },
      { value: 18, name: '二级告警' },
    ] }] })
  }
  if (trendRef.value) {
    const chart = echarts.init(trendRef.value)
    chart.setOption({
      xAxis: { type: 'category', data: Array.from({ length: 24 }, (_, i) => `${i}:00`) },
      yAxis: { type: 'value' },
      series: [{ type: 'line', smooth: true, data: Array.from({ length: 24 }, () => Math.random() * 100) }],
    })
  }
})
</script>

<style scoped>
.page { padding: 12px; background-color: #012136; color: #ffffff; }
.chart { height: 260px; }
</style>