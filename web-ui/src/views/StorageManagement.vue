<template>
  <div class="page">
    <el-tabs v-model="tab" type="card">
      <el-tab-pane label="1.3 存储容量" name="capacity">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>存储架构</template>
              <el-descriptions :column="1" size="small" border>
                <el-descriptions-item label="视频数据">H.265压缩，文件/对象存储</el-descriptions-item>
                <el-descriptions-item label="单路日均">≤20GB/天</el-descriptions-item>
                <el-descriptions-item label="保留周期">≥3个月</el-descriptions-item>
              </el-descriptions>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>时序数据库</template>
              <el-descriptions :column="1" size="small" border>
                <el-descriptions-item label="写入能力">≥1000条/秒</el-descriptions-item>
                <el-descriptions-item label="压缩/归档">冷热分层+TTL</el-descriptions-item>
              </el-descriptions>
            </el-card>
          </el-col>
        </el-row>
        <el-card style="margin-top:12px" shadow="hover">
          <template #header>写入吞吐监控</template>
          <div ref="throughputRef" class="chart" />
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="接口与安全" name="api">
        <el-card shadow="hover">
          <template #header>1.3 数据交互</template>
          <el-form label-width="140px">
            <el-form-item label="API接口">
              <el-checkbox-group v-model="apiList">
                <el-checkbox label="RESTful" />
                <el-checkbox label="MQTT" />
              </el-checkbox-group>
            </el-form-item>
            <el-form-item label="加密与鉴权">
              <el-checkbox-group v-model="security">
                <el-checkbox label="SSL/TLS" />
                <el-checkbox label="Token/OAuth" />
              </el-checkbox-group>
            </el-form-item>
          </el-form>
          <el-alert title="接口调用成功率≥99.9%，支持与SCADA/运维平台对接" type="success" show-icon />
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import * as echarts from 'echarts'
import { ref, onMounted } from 'vue'

const tab = ref<'capacity'|'api'>('capacity')
const apiList = ref(['RESTful', 'MQTT'])
const security = ref(['SSL/TLS'])
const throughputRef = ref<HTMLDivElement | null>(null)

onMounted(() => {
  if (throughputRef.value) {
    const chart = echarts.init(throughputRef.value)
    chart.setOption({
      grid: { left: 24, right: 12, top: 24, bottom: 24 },
      xAxis: { type: 'category', data: Array.from({ length: 24 }, (_, i) => `${i}:00`) },
      yAxis: { type: 'value' },
      series: [{ type: 'bar', data: Array.from({ length: 24 }, () => 900 + Math.round(Math.random() * 400)) }],
    })
  }
})
</script>

<style scoped>
.page { padding: 12px; }
.chart { height: 280px; }
</style>