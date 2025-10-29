<template>
  <div class="page">
    <el-tabs v-model="tab" type="card">
      <el-tab-pane label="1.2.1 时空对齐" name="align">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>时间对齐</template>
              <el-form label-width="120px">
                <el-form-item label="时间戳偏差">
                  <el-input v-model="tsOffset" placeholder="≤10ms" />
                </el-form-item>
                <el-form-item label="同步策略">
                  <el-select v-model="syncPolicy" style="width:240px">
                    <el-option label="事件对齐" value="event" />
                    <el-option label="窗口对齐" value="window" />
                  </el-select>
                </el-form-item>
              </el-form>
              <el-alert type="success" show-icon title="多源时间偏差控制 ≤10ms" />
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>空间坐标映射</template>
              <el-form label-width="120px">
                <el-form-item label="坐标系">
                  <el-input v-model="spaceAlign" placeholder="机器人/云台坐标系映射" />
                </el-form-item>
                <el-form-item label="定位精度">
                  <el-input placeholder="≤5cm / 云台角度≤0.1°" />
                </el-form-item>
                <el-form-item label="关联准确率">
                  <el-progress :percentage="99" />
                </el-form-item>
              </el-form>
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>

      <el-tab-pane label="特征提取与融合" name="feature">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-card>
              <template #header>图像特征(≤100ms/帧)</template>
              <el-tag type="danger">表面缺陷</el-tag>
              <el-tag type="warning" style="margin-left:6px">温度异常</el-tag>
              <el-tag style="margin-left:6px">局部放电</el-tag>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card>
              <template #header>时序趋势特征(≤50ms/条)</template>
              <div ref="trendRef" class="chart" />
            </el-card>
          </el-col>
        </el-row>
        <div style="margin-top:12px">
          <el-text>注意力机制权重：</el-text>
          <el-slider v-model="visionWeight" :min="0" :max="100" :step="1" show-input />
          <el-slider v-model="sensorWeight" :min="0" :max="100" :step="1" show-input />
          <el-alert type="success" show-icon title="融合频率 ≥1次/秒，融合后识别准确率≥95%" />
        </div>
      </el-tab-pane>

      <el-tab-pane label="数据清洗" name="clean">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>异常值与缺失值</template>
              <el-form label-width="120px">
                <el-form-item label="异常值处理">
                  <el-select v-model="outlierMethod">
                    <el-option label="IQR" value="IQR" />
                    <el-option label="Z-Score" value="Z" />
                  </el-select>
                </el-form-item>
                <el-form-item label="缺失数据填充">
                  <el-select v-model="missingMethod">
                    <el-option label="线性插值" value="linear" />
                    <el-option label="前向填充" value="ffill" />
                  </el-select>
                </el-form-item>
                <el-form-item label="完整性">
                  <el-progress :percentage="99.5" />
                </el-form-item>
              </el-form>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>性能指标</template>
              <el-descriptions :column="1" size="small" border>
                <el-descriptions-item label="清洗耗时">≤500ms/1000条</el-descriptions-item>
                <el-descriptions-item label="完整性">≥99.5%</el-descriptions-item>
              </el-descriptions>
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import * as echarts from 'echarts'
import { ref, onMounted } from 'vue'

const tab = ref<'align' | 'feature' | 'clean'>('align')

const tsOffset = ref('≤10ms')
const syncPolicy = ref('event')
const spaceAlign = ref('映射规则A')
const outlierMethod = ref('IQR')
const missingMethod = ref('linear')
const visionWeight = ref(60)
const sensorWeight = ref(40)

const trendRef = ref<HTMLDivElement | null>(null)

onMounted(() => {
  if (trendRef.value) {
    const chart = echarts.init(trendRef.value)
    chart.setOption({
      grid: { left: 24, right: 12, top: 24, bottom: 24 },
      xAxis: { type: 'category', data: Array.from({ length: 30 }, (_, i) => i) },
      yAxis: { type: 'value' },
      series: [{ type: 'line', data: Array.from({ length: 30 }, () => Math.random() * 2) }],
    })
  }
})
</script>

<style scoped>
.page { padding: 12px; }
.chart { height: 240px; }
</style>