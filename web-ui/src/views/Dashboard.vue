<template>
  <div class="dashboard">
    <el-row :gutter="12">
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>接入源状态</template>
          <el-statistic title="视频源在线" :value="12" suffix="/ 12" />
          <el-statistic title="传感源在线" :value="38" suffix="/ 40" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>数据质量</template>
          <el-statistic title="完整性" :value="99.7" suffix="%" />
          <el-statistic title="对齐准确率" :value="99.1" suffix="%" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>AI诊断</template>
          <el-statistic title="实时延迟" :value="85" suffix="ms" />
          <el-statistic title="单故障准确率" :value="95.4" suffix="%" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>存储与接口</template>
          <el-statistic title="TSDB写入" :value="1260" suffix="条/秒" />
          <el-statistic title="保留周期" :value="3" suffix="个月" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="12" style="margin-top: 12px;">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>告警趋势</template>
          <div ref="trendRef" class="chart" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>故障类型分布</template>
          <div ref="pieRef" class="chart" />
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top:12px" shadow="hover">
      <template #header>模块职责总结表</template>
      <el-table :data="tableData" size="small" border>
        <el-table-column prop="id" label="模块编号" width="90" />
        <el-table-column prop="name" label="模块名称" width="160" />
        <el-table-column prop="role" label="核心职责" />
        <el-table-column prop="tech" label="关键技术/功能" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import * as echarts from 'echarts'
import { onMounted, ref } from 'vue'

const trendRef = ref<HTMLDivElement | null>(null)
const pieRef = ref<HTMLDivElement | null>(null)

const tableData = [
  { id: '模块一', name: '数据接入与采集', role: '接入所有图像和传感数据', tech: '流媒体接入、协议解析、数据校验' },
  { id: '模块二', name: '数据融合与预处理', role: '清洗、对齐、融合多源数据', tech: '时空对齐、数据清洗、特征提取与融合' },
  { id: '模块三', name: 'AI分析与诊断引擎', role: '执行故障诊断和预测', tech: '故障诊断模型、时序预测模型、注意力机制' },
  { id: '模块四', name: '数据存储与管理', role: '存储和管理海量数据', tech: '时序数据库、视频压缩、API接口' },
  { id: '模块五', name: '结果展示与告警交互', role: '展示结果并触发告警', tech: '数据可视化、多级告警、人工反馈闭环' },
]

onMounted(() => {
  if (trendRef.value) {
    const chart = echarts.init(trendRef.value)
    chart.setOption({
      grid: { left: 24, right: 12, top: 24, bottom: 24 },
      xAxis: { type: 'category', data: Array.from({ length: 24 }, (_, i) => `${i}:00`) },
      yAxis: { type: 'value' },
      series: [{ type: 'line', smooth: true, data: Array.from({ length: 24 }, () => Math.round(Math.random() * 10)) }],
    })
  }
  if (pieRef.value) {
    const chart = echarts.init(pieRef.value)
    chart.setOption({
      tooltip: { trigger: 'item' },
      series: [{ type: 'pie', radius: ['30%', '55%'], data: [
        { value: 12, name: '绝缘故障' },
        { value: 8, name: '热故障' },
        { value: 5, name: '机械故障' },
        { value: 3, name: '外部故障' },
      ] }],
    })
  }
})
</script>

<style scoped>
.dashboard { padding: 12px; }
.chart { height: 300px; }
</style>