<template>
  <div class="page">
    <el-tabs v-model="tab" type="card">
      <el-tab-pane label="2.1 变压器故障诊断" name="diag">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>2.1.1 诊断范围</template>
              <el-checkbox-group v-model="diagScope">
                <el-checkbox label="绝缘故障" value="insulation" />
                <el-checkbox label="热故障" value="thermal" />
                <el-checkbox label="机械故障" value="mechanical" />
                <el-checkbox label="外部故障" value="external" />
              </el-checkbox-group>
              <el-descriptions :column="1" size="small" border style="margin-top:8px">
                <el-descriptions-item label="绝缘老化">油中CO/CO₂↑, 介损超标</el-descriptions-item>
                <el-descriptions-item label="绝缘击穿">局放量↑, 油中H₂/C₂H₂骤升</el-descriptions-item>
                <el-descriptions-item label="受潮">油中微水≥30ppm</el-descriptions-item>
                <el-descriptions-item label="热故障">低/中/高温过热分层</el-descriptions-item>
                <el-descriptions-item label="机械/外部">绕组变形/污闪/桩头过热/漏油</el-descriptions-item>
              </el-descriptions>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>2.1.2 技术指标</template>
              <el-descriptions :column="1" border size="small">
                <el-descriptions-item label="准确率">单故障≥95%，复合故障≥90%</el-descriptions-item>
                <el-descriptions-item label="时效">实时诊断≤100ms/条</el-descriptions-item>
                <el-descriptions-item label="输出">类型、关键参数、关联数据、置信度</el-descriptions-item>
              </el-descriptions>
              <el-divider />
              <el-table :data="diagResults" size="small" border>
                <el-table-column prop="type" label="故障类型" width="140" />
                <el-table-column prop="param" label="关键参数" />
                <el-table-column prop="confidence" label="置信度" width="120" />
              </el-table>
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>

      <el-tab-pane label="2.2 故障预测" name="forecast">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>2.2.1 预测范围与周期</template>
              <el-radio-group v-model="forecastHorizon">
                <el-radio-button label="short">短期(≤1小时)</el-radio-button>
                <el-radio-button label="mid">中期(1-7天)</el-radio-button>
                <el-radio-button label="long">长期(1-3个月)</el-radio-button>
              </el-radio-group>
              <el-descriptions :column="1" size="small" border style="margin-top:8px">
                <el-descriptions-item label="短期">15分钟/次，提前≥10分钟预警</el-descriptions-item>
                <el-descriptions-item label="中期">1天/次，提前≥24小时</el-descriptions-item>
                <el-descriptions-item label="长期">7天/次，提前≥1个月</el-descriptions-item>
              </el-descriptions>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover">
              <template #header>2.2.2 技术指标</template>
              <el-descriptions :column="1" size="small" border>
                <el-descriptions-item label="准确率">短≥92%，中≥88%，长≥85%</el-descriptions-item>
                <el-descriptions-item label="模型">注意力机制时序预测，自迭代（≈每月）</el-descriptions-item>
                <el-descriptions-item label="训练耗时">≤2小时/次</el-descriptions-item>
              </el-descriptions>
              <el-divider />
              <div ref="forecastRef" class="chart" />
              <el-alert title="输出：风险趋势、阈值预警、维护建议" type="info" show-icon />
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>

      <el-tab-pane label="2.3 展示与交互" name="ux">
        <el-card shadow="hover">
          <el-descriptions :column="2" size="small" border>
            <el-descriptions-item label="可视化">饼图/柱状图/折线图，加载≤3秒</el-descriptions-item>
            <el-descriptions-item label="报警联动">一级≤1秒，二级≤2秒</el-descriptions-item>
            <el-descriptions-item label="人工干预">误判/漏判标记纳入样本</el-descriptions-item>
            <el-descriptions-item label="自定义规则">阈值与规则5分钟内生效</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import * as echarts from 'echarts'
import { ref, onMounted } from 'vue'

const tab = ref<'diag' | 'forecast' | 'ux'>('diag')

const diagScope = ref(['insulation', 'thermal', 'mechanical', 'external'])
const diagResults = [
  { type: '热故障', param: '绕组温度升至95°C', confidence: '97%' },
  { type: '绝缘故障', param: '油中溶解气体H₂↑', confidence: '95%' },
]

const forecastHorizon = ref<'short'|'mid'|'long'>('mid')
const forecastRef = ref<HTMLDivElement | null>(null)

onMounted(() => {
  if (forecastRef.value) {
    const chart = echarts.init(forecastRef.value)
    chart.setOption({
      grid: { left: 24, right: 12, top: 24, bottom: 24 },
      xAxis: { type: 'category', data: Array.from({ length: 12 }, (_, i) => `T${i}`) },
      yAxis: { type: 'value' },
      series: [{ type: 'line', smooth: true, data: Array.from({ length: 12 }, () => 80 + Math.random() * 20) }],
    })
  }
})
</script>

<style scoped>
.page { padding: 12px; }
.chart { height: 240px; }
</style>