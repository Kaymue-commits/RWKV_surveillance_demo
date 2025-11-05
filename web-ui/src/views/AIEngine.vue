<template>
  <div class="page">
    <el-tabs v-model="activeMainTab" type="card">
      <!-- 故障诊断主标签 -->
      <el-tab-pane label="2.1 变压器故障诊断" name="diagnosis">
        <el-card shadow="hover" class="main-card">
          <template #header>
            <div class="header-buttons">
              <el-button type="primary" @click="navigateTo('故障诊断/DiagnosisScope.vue')">2.1.1 故障诊断范围</el-button>
              <el-button type="primary" @click="navigateTo('故障诊断/DiagnosisTechnicalIndicators.vue')">2.1.2 诊断技术指标</el-button>
            </div>
          </template>
          
          <!-- 故障诊断概览 -->
          <el-row :gutter="12">
            <el-col :span="12">
              <el-card shadow="hover">
                <template #header>故障诊断概述</template>
                <el-descriptions :column="1" size="small" border>
                  <el-descriptions-item label="诊断范围">绝缘故障、热故障、机械故障、外部故障</el-descriptions-item>
                  <el-descriptions-item label="关键特征">油色谱分析、温度监测、振动监测、图像识别</el-descriptions-item>
                  <el-descriptions-item label="诊断准确率">单一故障≥95%，复合故障≥90%</el-descriptions-item>
                </el-descriptions>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="hover">
                <template #header>典型故障分布</template>
                <div ref="diagnosisPieChartRef" class="chart" />
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </el-tab-pane>

      <!-- 故障预测主标签 -->
      <el-tab-pane label="2.2 故障预测" name="forecast">
        <el-card shadow="hover" class="main-card">
          <template #header>
            <div class="header-buttons">
              <el-button type="primary" @click="navigateTo('故障预测/ForecastScope.vue')">2.2.1 预测范围与周期</el-button>
              <el-button type="primary" @click="navigateTo('故障预测/ForecastTechnicalIndicators.vue')">2.2.2 预测技术指标</el-button>
            </div>
          </template>
          
          <!-- 故障预测概览 -->
          <el-row :gutter="12">
            <el-col :span="12">
              <el-card shadow="hover">
                <template #header>故障预测概述</template>
                <el-descriptions :column="1" size="small" border>
                  <el-descriptions-item label="预测周期">短期(1小时内)、中期(1-7天)、长期(1-3个月)</el-descriptions-item>
                  <el-descriptions-item label="预测方法">注意力机制时序预测模型</el-descriptions-item>
                  <el-descriptions-item label="模型更新">每月自动迭代更新</el-descriptions-item>
                </el-descriptions>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="hover">
                <template #header>预测准确率趋势</template>
                <div ref="forecastTrendChartRef" class="chart" />
              </el-card>
            </el-col>
          </el-row>
          
          <!-- 短期预测 -->
          <el-row :gutter="12" style="margin-top: 20px;">
            <el-col :span="24">
              <el-card shadow="hover">
                <template #header>
                  <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>短期故障预测（1小时内突发性故障）</span>
                    <el-tag type="primary" effect="dark">预测周期：15分钟/次 | 预警时间：≥10分钟</el-tag>
                  </div>
                </template>
                <div class="forecast-section">
                  <div class="forecast-metrics-container">
                    <div class="forecast-metrics">
                      <el-descriptions :column="2" size="small" border>
                        <el-descriptions-item label="局部放电量" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ shortTermMetrics.dischargeValue }}</div>
                            <div class="metric-unit">pC</div>
                            <div class="metric-status" :class="shortTermMetrics.dischargeStatus">
                              {{ shortTermMetrics.dischargeStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="局部放电次数" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ shortTermMetrics.dischargeCount }}</div>
                            <div class="metric-unit">次/分钟</div>
                            <div class="metric-status" :class="shortTermMetrics.dischargeCountStatus">
                              {{ shortTermMetrics.dischargeCountStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="热点温度变化率" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ shortTermMetrics.tempChangeRate }}</div>
                            <div class="metric-unit">℃/min</div>
                            <div class="metric-status" :class="shortTermMetrics.tempChangeRateStatus">
                              {{ shortTermMetrics.tempChangeRateStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="振动幅值突变" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ shortTermMetrics.vibrationChange }}</div>
                            <div class="metric-unit">mm/s</div>
                            <div class="metric-status" :class="shortTermMetrics.vibrationChangeStatus">
                              {{ shortTermMetrics.vibrationChangeStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                      </el-descriptions>
                    </div>
                    
                    <!-- 短期预测风险分布 -->
                    <div class="short-term-risk-distribution" style="margin-top: 20px;">
                      <h4>故障风险分布</h4>
                      <div ref="shortTermRiskDistributionRef" class="risk-chart" />
                    </div>
                  </div>
                  <div class="forecast-chart-container">
                    <!-- 短期预测指标图表 -->
                    <div class="chart-header">
                      <span>关键指标变化趋势</span>
                      <el-select v-model="shortTermPredictor" placeholder="选择预测指标" style="width: 150px;">
                        <el-option label="局部放电量" value="discharge" />
                        <el-option label="热点温度" value="temperature" />
                      </el-select>
                    </div>
                    <div ref="shortTermChartRef" class="forecast-chart" />
                    
                    <!-- 多场景预测曲线 -->
                    <div class="multi-scenario-chart-container">
                      <div class="chart-header">
                        <span>多场景预测分析</span>
                        <span class="scenario-legend">
                          <span><i class="scenario-icon best"></i> 最佳情况</span>
                          <span><i class="scenario-icon likely"></i> 最可能情况</span>
                          <span><i class="scenario-icon worst"></i> 最坏情况</span>
                        </span>
                      </div>
                      <div ref="shortTermMultiScenarioChartRef" class="forecast-chart" />
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
          
          <!-- 中期预测 -->
          <el-row :gutter="12" style="margin-top: 20px;">
            <el-col :span="24">
              <el-card shadow="hover">
                <template #header>
                  <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>中期故障预测（1~7天渐进性故障）</span>
                    <el-tag type="warning" effect="dark">预测周期：1天/次 | 预警时间：≥24小时</el-tag>
                  </div>
                </template>
                <div class="forecast-section">
                  <div class="forecast-metrics-container">
                    <div class="forecast-metrics">
                      <el-descriptions :column="2" size="small" border>
                        <el-descriptions-item label="油中H₂含量" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ midTermMetrics.h2Content }}</div>
                            <div class="metric-unit">ppm</div>
                            <div class="metric-status" :class="midTermMetrics.h2ContentStatus">
                              {{ midTermMetrics.h2ContentStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="油中C₂H₂含量" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ midTermMetrics.c2h2Content }}</div>
                            <div class="metric-unit">ppm</div>
                            <div class="metric-status" :class="midTermMetrics.c2h2ContentStatus">
                              {{ midTermMetrics.c2h2ContentStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="绕组直流电阻变化" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ midTermMetrics.resistanceChange }}</div>
                            <div class="metric-unit">%</div>
                            <div class="metric-status" :class="midTermMetrics.resistanceChangeStatus">
                              {{ midTermMetrics.resistanceChangeStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="介质损耗因数" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ midTermMetrics.dissipationFactor }}</div>
                            <div class="metric-unit">%</div>
                            <div class="metric-status" :class="midTermMetrics.dissipationFactorStatus">
                              {{ midTermMetrics.dissipationFactorStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                      </el-descriptions>
                    </div>
                  </div>
                  <div class="forecast-chart-container">
                    <!-- 中期预测曲线 -->
                    <div class="chart-header">
                      <span>关键指标变化趋势</span>
                      <el-select v-model="midTermPredictor" placeholder="选择预测指标" style="width: 150px;">
                        <el-option label="油中H₂含量" value="h2" />
                        <el-option label="油中C₂H₂含量" value="c2h2" />
                      </el-select>
                    </div>
                    <div ref="midTermChartRef" class="forecast-chart" />
                    
                    <!-- 预测周期对比曲线 -->
                    <div class="multi-scenario-chart-container">
                      <div class="chart-header">
                        <span>预测周期对比分析</span>
                        <span class="scenario-legend">
                          <span><i class="scenario-icon short"></i> 短期预测</span>
                          <span><i class="scenario-icon mid"></i> 中期预测</span>
                          <span><i class="scenario-icon long"></i> 长期预测</span>
                        </span>
                      </div>
                      <div ref="midTermCycleChartRef" class="forecast-chart" />
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
          
          <!-- 长期预测 -->
          <el-row :gutter="12" style="margin-top: 20px;">
            <el-col :span="24">
              <el-card shadow="hover">
                <template #header>
                  <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>长期故障预测（1-3个月寿命相关故障）</span>
                    <el-tag type="info" effect="dark">预测周期：7天/次 | 预警时间：≥1个月</el-tag>
                  </div>
                </template>
                <div class="forecast-section">
                  <div class="forecast-metrics-container">
                    <div class="forecast-metrics">
                      <el-descriptions :column="2" size="small" border>
                        <el-descriptions-item label="绕组绝缘寿命剩余" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ longTermMetrics.insulationLifeRemaining }}</div>
                            <div class="metric-unit">%</div>
                            <div class="metric-status" :class="longTermMetrics.insulationLifeRemainingStatus">
                              {{ longTermMetrics.insulationLifeRemainingStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="油质劣化指数" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ longTermMetrics.oilDegradationIndex }}</div>
                            <div class="metric-unit">-</div>
                            <div class="metric-status" :class="longTermMetrics.oilDegradationIndexStatus">
                              {{ longTermMetrics.oilDegradationIndexStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="老化率趋势" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ longTermMetrics.agingRate }}</div>
                            <div class="metric-unit">%/月</div>
                            <div class="metric-status" :class="longTermMetrics.agingRateStatus">
                              {{ longTermMetrics.agingRateStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                        <el-descriptions-item label="运行年限" :span="1">
                          <div class="metric-item">
                            <div class="metric-value">{{ longTermMetrics.operationYears }}</div>
                            <div class="metric-unit">年</div>
                            <div class="metric-status" :class="longTermMetrics.operationYearsStatus">
                              {{ longTermMetrics.operationYearsStatus === 'normal' ? '正常' : '异常' }}
                            </div>
                          </div>
                        </el-descriptions-item>
                      </el-descriptions>
                    </div>
                  </div>
                  <div class="forecast-chart-container">
                    <!-- 长期预测曲线 -->
                    <div class="chart-header">
                      <span>关键指标变化趋势</span>
                      <el-select v-model="longTermPredictor" placeholder="选择预测指标" style="width: 150px;">
                        <el-option label="绕组绝缘寿命" value="insulation" />
                        <el-option label="油质劣化指数" value="degradation" />
                      </el-select>
                    </div>
                    <div ref="longTermChartRef" class="forecast-chart" />
                    
                    <!-- 三阶段预测对比曲线 -->
                    <div class="multi-scenario-chart-container">
                      <div class="chart-header">
                        <span>三阶段预测对比分析</span>
                        <span class="scenario-legend">
                          <span><i class="scenario-icon short"></i> 短期（1小时）</span>
                          <span><i class="scenario-icon mid"></i> 中期（1~7天）</span>
                          <span><i class="scenario-icon long"></i> 长期（1~3个月）</span>
                        </span>
                      </div>
                      <div ref="longTermComparisonChartRef" class="forecast-chart" />  
                    </div>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
          
          <!-- 预测模块整合完成 -->
          <!-- 已将预测周期对比曲线、三阶段预测对比曲线、变压器故障预测可视化、目标指标多场景预测曲线
               功能整合到短期、中期、长期三个预测模块中 -->
        </el-card>
      </el-tab-pane>

      <!-- 展示与交互主标签 -->
      <el-tab-pane label="2.3 展示与交互" name="ux">
        <el-card shadow="hover" class="main-card">
          <template #header>
            <div class="header-buttons">
              <el-button type="primary" @click="navigateTo('展示与交互/VisualizationFeatures.vue')">2.3.1 可视化功能</el-button>
              <el-button type="primary" @click="navigateTo('展示与交互/UserInteraction.vue')">2.3.2 用户交互</el-button>
            </div>
          </template>
          
          <!-- 可视化概览 -->
          <el-row :gutter="12">
            <el-col :span="12">
              <el-card shadow="hover">
                <template #header>交互功能概述</template>
                <el-descriptions :column="1" size="small" border>
                  <el-descriptions-item label="可视化">饼图/柱状图/折线图，加载≤3秒</el-descriptions-item>
                  <el-descriptions-item label="报警联动">一级≤1秒，二级≤2秒</el-descriptions-item>
                  <el-descriptions-item label="人工干预">误判/漏判标记纳入样本</el-descriptions-item>
                  <el-descriptions-item label="自定义规则">阈值与规则5分钟内生效</el-descriptions-item>
                </el-descriptions>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="hover">
                <template #header>交互响应时间</template>
                <div ref="interactionTimeChartRef" class="chart" />
              </el-card>
            </el-col>
          </el-row>
          
          <!-- 数据可视化曲线图表 -->
          <el-row :gutter="12" style="margin-top: 20px;">
            <el-col :span="24">
              <el-card shadow="hover">
                <template #header>
                  <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>设备性能指标变化趋势</span>
                    <el-select v-model="selectedPerformanceIndicator" placeholder="选择性能指标" style="width: 200px;">
                      <el-option label="温度变化" value="temperature" />
                      <el-option label="压力变化" value="pressure" />
                      <el-option label="振动幅度" value="vibration" />
                      <el-option label="能耗监测" value="energy" />
                    </el-select>
                  </div>
                </template>
                <div ref="performanceTrendChartRef" class="chart large-chart" />
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </el-tab-pane>
      
      <!-- 图像生成主标签 -->
      <el-tab-pane label="2.4 图像生成" name="image-generation">
        <el-card shadow="hover" class="main-card">
          <template #header>
            <div class="header-buttons">
              <el-button type="primary" @click="navigateToImageGeneration">2.4.1 AI图像生成系统</el-button>
            </div>
          </template>
          
          <!-- 图像生成概览 -->
          <el-row :gutter="12">
            <el-col :span="12">
              <el-card shadow="hover">
                <template #header>图像生成概述</template>
                <el-descriptions :column="1" size="small" border>
                  <el-descriptions-item label="生成类型">变压器可见光图像、红外热成像</el-descriptions-item>
                  <el-descriptions-item label="支持设备">油浸式变压器、干式变压器</el-descriptions-item>
                  <el-descriptions-item label="图像特性">相位选择、状态模拟、温度分布</el-descriptions-item>
                  <el-descriptions-item label="交互功能">图像缩放、对比查看、保存下载</el-descriptions-item>
                </el-descriptions>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="hover">
                <template #header>应用场景</template>
                <div class="scenario-list">
                  <div class="scenario-item">
                    <el-icon class="scenario-icon"><View /></el-icon>
                    <span>设备培训与教学</span>
                  </div>
                  <div class="scenario-item">
                    <el-icon class="scenario-icon"><WarningFilled /></el-icon>
                    <span>故障模拟与演示</span>
                  </div>
                  <div class="scenario-item">
                    <el-icon class="scenario-icon"><DataAnalysis /></el-icon>
                    <span>数据可视化增强</span>
                  </div>
                  <div class="scenario-item">
                    <el-icon class="scenario-icon"><Refresh /></el-icon>
                    <span>历史状态重建</span>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
          
          <!-- 简化版图像生成控制面板 -->
          <el-row :gutter="12" style="margin-top: 20px;">
            <el-col :span="24">
              <el-card shadow="hover">
                <template #header>
                  <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>图像生成预览</span>
                    <el-button type="success" @click="navigateToImageGeneration">
                      <el-icon><ArrowRight /></el-icon> 前往完整功能页面
                    </el-button>
                  </div>
                </template>
                
                <div class="simple-image-generation">
                  <el-row :gutter="20">
                    <el-col :span="8">
                      <el-form :model="simpleImageConfig" label-width="100px" size="small">
                        <el-form-item label="设备类型">
                          <el-select v-model="simpleImageConfig.deviceType" placeholder="选择设备类型">
                            <el-option label="油浸式变压器" value="oil-immersed" />
                            <el-option label="干式变压器" value="dry-type" />
                          </el-select>
                        </el-form-item>
                        <el-form-item label="图像类型">
                          <el-select v-model="simpleImageConfig.imageType" placeholder="选择图像类型">
                            <el-option label="可见光图像" value="visible" />
                            <el-option label="红外热成像" value="thermal" />
                          </el-select>
                        </el-form-item>
                        <el-form-item label="状态模拟">
                          <el-select v-model="simpleImageConfig.status" placeholder="选择状态">
                            <el-option label="正常运行" value="normal" />
                            <el-option label="局部过热" value="overheating" />
                            <el-option label="局部放电" value="discharge" />
                          </el-select>
                        </el-form-item>
                        <el-form-item>
                          <el-button type="primary" @click="generateSimpleImage" :loading="isGeneratingImage" style="width: 100%;">
                            <el-icon><Refresh /></el-icon> 生成预览图像
                          </el-button>
                        </el-form-item>
                      </el-form>
                    </el-col>
                    
                    <el-col :span="16">
                      <!-- 预览图像展示 -->
                      <div class="preview-container">
                        <div v-if="previewImage" class="preview-image-wrapper">
                          <img :src="previewImage" alt="预览图像" class="preview-image" />
                        </div>
                        <div v-else class="preview-placeholder">
                          <el-icon class="placeholder-icon"><Picture /></el-icon>
                          <p>点击生成按钮创建预览图像</p>
                        </div>
                        
                        <!-- 图像分析结果 -->
                        <div v-if="imageAnalysisResult" class="analysis-result">
                          <el-alert
                            :title="imageAnalysisResult.title"
                            :type="imageAnalysisResult.type"
                            :description="imageAnalysisResult.description"
                            show-icon
                            style="margin-top: 15px;"
                          />
                        </div>
                      </div>
                    </el-col>
                  </el-row>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import * as echarts from 'echarts'
import { ref, reactive, onMounted, watch, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { View, WarningFilled, DataAnalysis, Refresh, Picture, ArrowRight } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const activeMainTab = ref('diagnosis')

// 根据路由路径自动切换标签页
const updateActiveTabFromRoute = () => {
  const path = route.path
  if (path.includes('fault-diagnosis')) {
    activeMainTab.value = 'diagnosis'
  } else if (path.includes('fault-forecast')) {
    activeMainTab.value = 'forecast'
  } else if (path.includes('display-interaction')) {
    activeMainTab.value = 'ux'
  } else if (path.includes('image-generation')) {
    activeMainTab.value = 'image-generation'
  } else if (path === '/ai-engine/overview') {
    // 设置默认标签页为诊断页
    activeMainTab.value = 'diagnosis'
  }
}

// 监听路由变化
watch(() => route.path, () => {
  updateActiveTabFromRoute()
})

// 初始化标签页切换逻辑
const initTabSwitching = () => {
  updateActiveTabFromRoute()
}
const diagnosisPieChartRef = ref<HTMLDivElement | null>(null)
const forecastTrendChartRef = ref<HTMLDivElement | null>(null)
const shortTermChartRef = ref<HTMLDivElement | null>(null)
const shortTermRiskDistributionRef = ref<HTMLDivElement | null>(null)
const shortTermMultiScenarioChartRef = ref<HTMLDivElement | null>(null)
const midTermChartRef = ref<HTMLDivElement | null>(null)
const midTermCycleChartRef = ref<HTMLDivElement | null>(null)
const longTermChartRef = ref<HTMLDivElement | null>(null)
const longTermComparisonChartRef = ref<HTMLDivElement | null>(null)
const multiScenarioChartRef = ref<HTMLDivElement | null>(null)
const interactionTimeChartRef = ref<HTMLDivElement | null>(null)
const forecastComparisonChartRef = ref<HTMLDivElement | null>(null)
const performanceTrendChartRef = ref<HTMLDivElement | null>(null)
// 已移除独立可视化模块的图表引用
// 相关功能已整合到短期、中期、长期预测模块中
// 图像生成相关
const simpleImageConfig = reactive({
  deviceType: 'oil-immersed',
  imageType: 'visible',
  status: 'normal'
})
const previewImage = ref('')
const isGeneratingImage = ref(false)
const imageAnalysisResult = ref<any>(null)
const selectedPredictor = ref('discharge')
const selectedPerformanceIndicator = ref('temperature')
const selectedForecastIndicator = ref('faultProbability')
const shortTermPredictor = ref('discharge')
const midTermPredictor = ref('h2')
const longTermPredictor = ref('insulation')

// 短期预测指标
const shortTermMetrics = reactive({
  dischargeValue: 350,
  dischargeValueStatus: 'normal',
  dischargeCount: 8,
  dischargeCountStatus: 'normal',
  tempChangeRate: 0.3,
  tempChangeRateStatus: 'normal',
  vibrationChange: 0.15,
  vibrationChangeStatus: 'normal'
})

// 中期预测指标
const midTermMetrics = reactive({
  h2Content: 85,
  h2ContentStatus: 'warning',
  c2h2Content: 2,
  c2h2ContentStatus: 'normal',
  resistanceChange: 5.2,
  resistanceChangeStatus: 'warning',
  dissipationFactor: 0.8,
  dissipationFactorStatus: 'normal'
})

// 长期预测指标
const longTermMetrics = reactive({
  insulationLifeRemaining: 72,
  insulationLifeRemainingStatus: 'normal',
  oilDegradationIndex: 65,
  oilDegradationIndexStatus: 'warning',
  agingRate: 3.8,
  agingRateStatus: 'normal',
  operationYears: 12,
  operationYearsStatus: 'normal'
})

// 导航到具体的子组件页面
const navigateTo = (componentPath: string) => {
  // 实现实际的路由导航逻辑
  
  // 转换路径格式为路由格式
  let routePath = componentPath.replace(/\//g, '/')
  router.push({ path: `/ai-engine/${routePath}` })
}

// 导航到图像生成页面
const navigateToImageGeneration = () => {
  router.push('/ai-engine/image-generation')
}

// 生成简单预览图像
const generateSimpleImage = async () => {
  isGeneratingImage.value = true
  
  try {
    // 模拟图像生成延迟
    await new Promise(resolve => setTimeout(resolve, 800))
    
    // 生成模拟图像URL
    const statusParam = simpleImageConfig.status === 'normal' ? 'normal' : 'fault'
    previewImage.value = `https://via.placeholder.com/600x400?text=Transformer+${simpleImageConfig.deviceType}+${simpleImageConfig.imageType}+${statusParam}`
    
    // 生成分析结果
    generateImageAnalysis()
  } catch (error) {
  } finally {
    isGeneratingImage.value = false
  }
}

// 生成图像分析结果
const generateImageAnalysis = () => {
  switch (simpleImageConfig.status) {
    case 'normal':
      imageAnalysisResult.value = {
        title: '设备状态正常',
        type: 'success',
        description: `AI分析显示${simpleImageConfig.deviceType === 'oil-immersed' ? '油浸式' : '干式'}变压器运行状态良好，未发现明显异常。`
      }
      break
    case 'overheating':
      imageAnalysisResult.value = {
        title: '检测到局部过热',
        type: 'warning',
        description: `在${simpleImageConfig.deviceType === 'oil-immersed' ? '油浸式' : '干式'}变压器中检测到局部过热现象，建议检查绕组和接头温度。`
      }
      break
    case 'discharge':
      imageAnalysisResult.value = {
        title: '检测到局部放电',
        type: 'danger',
        description: `发现疑似局部放电信号，可能存在绝缘缺陷，建议立即进行深入检测。`
      }
      break
  }
}

// 获取预测指标数据的函数 - 为多场景预测提供数据支持
const getPredictorData = (predictor: string) => {
  switch (predictor) {
    case 'discharge':
      return {
        title: '局部放电量预测',
        unit: 'pC',
        timeData: ['0分钟', '15分钟', '30分钟', '45分钟', '60分钟'],
        bestCaseData: [350, 355, 360, 365, 370],
        mostLikelyData: [350, 360, 375, 385, 400],
        worstCaseData: [350, 370, 395, 420, 450]
      }
    case 'temperature':
      return {
        title: '热点温度预测',
        unit: '°C',
        timeData: ['0分钟', '15分钟', '30分钟', '45分钟', '60分钟'],
        bestCaseData: [85, 86, 87, 88, 89],
        mostLikelyData: [85, 87, 89, 91, 93],
        worstCaseData: [85, 89, 93, 97, 100]
      }
    case 'h2':
      return {
        title: '油中H₂含量预测',
        unit: 'ppm',
        timeData: ['第1天', '第2天', '第3天', '第4天', '第5天', '第6天', '第7天'],
        bestCaseData: [85, 88, 90, 92, 94, 96, 98],
        mostLikelyData: [85, 90, 98, 105, 115, 125, 135],
        worstCaseData: [85, 95, 105, 118, 132, 148, 165]
      }
    case 'c2h2':
      return {
        title: '油中C₂H₂含量预测',
        unit: 'ppm',
        timeData: ['第1天', '第2天', '第3天', '第4天', '第5天', '第6天', '第7天'],
        bestCaseData: [2, 2.05, 2.1, 2.15, 2.2, 2.25, 2.3],
        mostLikelyData: [2, 2.1, 2.3, 2.5, 2.8, 3.2, 3.5],
        worstCaseData: [2, 2.2, 2.6, 3.1, 3.7, 4.4, 5.2]
      }
    case 'insulation':
      return {
        title: '绕组绝缘寿命预测',
        unit: '%',
        timeData: ['当前', '1个月', '2个月', '3个月'],
        bestCaseData: [72, 71, 70, 69],
        mostLikelyData: [72, 69, 65, 60],
        worstCaseData: [72, 65, 55, 42]
      }
    case 'degradation':
      return {
        title: '油质劣化指数预测',
        unit: '',
        timeData: ['当前', '1个月', '2个月', '3个月'],
        bestCaseData: [65, 66, 67, 68],
        mostLikelyData: [65, 68, 72, 76],
        worstCaseData: [65, 73, 80, 88]
      }
    default:
      return {
        title: '默认预测指标',
        unit: '',
        timeData: [],
        bestCaseData: [],
        mostLikelyData: [],
        worstCaseData: []
      }
  }
}

// 初始化交互响应时间图表
const initInteractionTimeChart = () => {
  if (!interactionTimeChartRef.value) return
  
  const chart = echarts.init(interactionTimeChartRef.value)
  chart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    legend: {
      data: ['响应时间']
    },
    xAxis: {
      type: 'category',
      data: ['图表加载', '报警联动', '规则调整', '数据导出', '模型更新']
    },
    yAxis: {
      type: 'value',
      name: '响应时间(秒)'
    },
    series: [{
      name: '响应时间',
      type: 'bar',
      data: [1.2, 0.8, 2.1, 0.5, 3.2],
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#83bff6' },
          { offset: 0.5, color: '#188df0' },
          { offset: 1, color: '#188df0' }
        ])
      }
    }]
  })
  
  window.addEventListener('resize', () => chart.resize())
}

onMounted(() => {
  // 初始化标签页切换逻辑
  initTabSwitching()
  
  // 初始化故障类型分布饼图
  if (diagnosisPieChartRef.value) {
    const chart = echarts.init(diagnosisPieChartRef.value)
    chart.setOption({
      tooltip: {
        trigger: 'item'
      },
      legend: {
        orient: 'vertical',
        left: 'left'
      },
      series: [{
        name: '故障类型',
        type: 'pie',
        radius: '50%',
        data: [
          { value: 35, name: '绝缘故障' },
          { value: 25, name: '热故障' },
          { value: 20, name: '机械故障' },
          { value: 20, name: '外部故障' }
        ],
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }]
    })
    
    window.addEventListener('resize', () => chart.resize())
  }
  
  // 初始化预测准确率趋势图
  if (forecastTrendChartRef.value) {
    const chart = echarts.init(forecastTrendChartRef.value)
    chart.setOption({
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: ['短期预测', '中期预测', '长期预测']
      },
      xAxis: {
        type: 'category',
        data: ['1月', '2月', '3月', '4月', '5月', '6月']
      },
      yAxis: {
        type: 'value',
        name: '准确率(%)',
        min: 80,
        max: 100
      },
      series: [
        {
          name: '短期预测',
          type: 'line',
          data: [91, 91.5, 92, 92.5, 93, 93.5],
          smooth: true
        },
        {
          name: '中期预测',
          type: 'line',
          data: [86, 86.5, 87, 87.5, 88, 89.2],
          smooth: true
        },
        {
          name: '长期预测',
          type: 'line',
          data: [83, 83.5, 84, 84.5, 85, 86.7],
          smooth: true
        }
      ]
    })
    
    window.addEventListener('resize', () => chart.resize())
  }
  
  // 初始化交互响应时间图表
  initInteractionTimeChart()
  
  // 初始化性能指标趋势图表
  initPerformanceTrendChart()
  
  // 初始化所有预测相关图表
  initShortTermChart()
  initShortTermRiskDistribution()
  initShortTermMultiScenarioChart()
  initMidTermChart()
  initMidTermCycleChart()
  initLongTermChart()
  initLongTermComparisonChart()
})

// 监听预测指标选择变化
watch(shortTermPredictor, () => {
  initShortTermChart()
  initShortTermMultiScenarioChart()
})

watch(midTermPredictor, () => {
  initMidTermChart()
})

watch(longTermPredictor, () => {
  initLongTermChart()
  initLongTermComparisonChart()
})

// 初始化多场景预测曲线图表
const initMultiScenarioChart = () => {
  if (!multiScenarioChartRef.value) return
  
  const chart = echarts.init(multiScenarioChartRef.value)
  
  // 获取当前选择的预测指标数据
  const chartData = getPredictorData(selectedPredictor.value)
  
  const option = {
    // 标题配置
    title: {
      text: chartData.title,
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'normal'
      }
    },
    
    // 提示框配置
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#6a7985'
        }
      },
      formatter: function(params: any) {
        let result = params[0].name + '<br/>'
        params.forEach((param: any) => {
          result += `${param.marker}${param.seriesName}: ${param.value}${chartData.unit}<br/>`
        })
        return result
      }
    },
    
    // 图例配置
    legend: {
      data: ['最佳情况', '最可能情况', '最坏情况'],
      top: 30
    },
    
    // 工具栏配置 - 提供缩放和平移功能
    toolbox: {
      feature: {
        dataZoom: {
          yAxisIndex: 'none'
        },
        restore: {},
        saveAsImage: {}
      },
      top: 5
    },
    
    // 网格配置
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true
    },
    
    // 数据缩放配置 - 实现高性能大数据量交互
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100
      },
      {
        start: 0,
        end: 100,
        handleIcon: 'M10.7,11.9v-1.3H9.3v1.3c-4.9,0.3-8.8,4.4-8.8,9.4c0,5,3.9,9.1,8.8,9.4v1.3h1.3v-1.3c4.9-0.3,8.8-4.4,8.8-9.4C19.5,16.3,15.6,12.2,10.7,11.9z M13.3,24.4H6.7V23h6.6V24.4z M13.3,19.6H6.7v-1.4h6.6V19.6z',
        handleSize: '80%',
        handleStyle: {
          color: '#fff',
          shadowBlur: 3,
          shadowColor: 'rgba(0, 0, 0, 0.6)',
          shadowOffsetX: 2,
          shadowOffsetY: 2
        }
      }
    ],
    
    // X轴配置
    xAxis: {
      type: 'category',
      boundaryGap: false,
      name: '时间',
      data: chartData.timeData,
      axisLabel: {
        interval: Math.floor(chartData.timeData.length / 10), // 智能调整标签密度
        rotate: 45
      }
    },
    
    // Y轴配置
    yAxis: {
      type: 'value',
      name: chartData.unit,
      axisLabel: {
        formatter: `{value} ${chartData.unit}`
      }
    },
    
    // 系列配置
    series: [
      {
        name: '最佳情况',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 4,
        data: chartData.bestCaseData,
        itemStyle: {
          color: '#52c41a'
        },
        lineStyle: {
          width: 2
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            borderWidth: 2,
            borderColor: '#fff',
            shadowBlur: 10,
            shadowColor: 'rgba(82, 196, 26, 0.6)'
          }
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {offset: 0, color: 'rgba(82, 196, 26, 0.3)'},
            {offset: 1, color: 'rgba(82, 196, 26, 0.05)'}
          ])
        }
      },
      {
        name: '最可能情况',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 4,
        data: chartData.mostLikelyData,
        itemStyle: {
          color: '#1890ff'
        },
        lineStyle: {
          width: 3
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            borderWidth: 2,
            borderColor: '#fff',
            shadowBlur: 10,
            shadowColor: 'rgba(24, 144, 255, 0.6)'
          }
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {offset: 0, color: 'rgba(24, 144, 255, 0.3)'},
            {offset: 1, color: 'rgba(24, 144, 255, 0.05)'}
          ])
        }
      },
      {
        name: '最坏情况',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 4,
        data: chartData.worstCaseData,
        itemStyle: {
          color: '#f5222d'
        },
        lineStyle: {
          width: 2,
          type: 'dashed'
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            borderWidth: 2,
            borderColor: '#fff',
            shadowBlur: 10,
            shadowColor: 'rgba(245, 34, 45, 0.6)'
          }
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {offset: 0, color: 'rgba(245, 34, 45, 0.3)'},
            {offset: 1, color: 'rgba(245, 34, 45, 0.05)'}
          ])
        }
      }
    ]
  }
  
  chart.setOption(option)
  
  // 添加窗口大小变化监听，实现响应式设计
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

// 初始化性能指标趋势图表
const initPerformanceTrendChart = () => {
  if (!performanceTrendChartRef.value) return
  
  const chart = echarts.init(performanceTrendChartRef.value)
  
  // 获取当前选择的性能指标数据
  const chartData = getPerformanceIndicatorData(selectedPerformanceIndicator.value)
  
  const option = {
    // 标题配置
    title: {
      text: chartData.title,
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'normal'
      }
    },
    
    // 提示框配置
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#6a7985'
        }
      },
      formatter: function(params: any) {
        let result = params[0].name + '<br/>'
        params.forEach((param: any) => {
          result += `${param.marker}${param.seriesName}: ${param.value}${chartData.unit}<br/>`
        })
        return result
      }
    },
    
    // 图例配置
    legend: {
      data: chartData.legendData,
      top: 30
    },
    
    // 工具栏配置 - 提供缩放和数据范围调整功能
    toolbox: {
      feature: {
        dataZoom: {
          yAxisIndex: 'none'
        },
        dataView: {
          readOnly: false
        },
        restore: {},
        saveAsImage: {}
      },
      top: 5
    },
    
    // 网格配置
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true
    },
    
    // 数据缩放配置 - 实现高性能大数据量交互
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100
      },
      {
        start: 0,
        end: 100,
        handleIcon: 'M10.7,11.9v-1.3H9.3v1.3c-4.9,0.3-8.8,4.4-8.8,9.4c0,5,3.9,9.1,8.8,9.4v1.3h1.3v-1.3c4.9-0.3,8.8-4.4,8.8-9.4C19.5,16.3,15.6,12.2,10.7,11.9z M13.3,24.4H6.7V23h6.6V24.4z M13.3,19.6H6.7v-1.4h6.6V19.6z',
        handleSize: '80%',
        handleStyle: {
          color: '#fff',
          shadowBlur: 3,
          shadowColor: 'rgba(0, 0, 0, 0.6)',
          shadowOffsetX: 2,
          shadowOffsetY: 2
        }
      }
    ],
    
    // X轴配置
    xAxis: {
      type: 'category',
      boundaryGap: false,
      name: '时间',
      data: chartData.timeData,
      axisLabel: {
        interval: Math.floor(chartData.timeData.length / 10), // 智能调整标签密度
        rotate: 45
      }
    },
    
    // Y轴配置
    yAxis: {
      type: 'value',
      name: chartData.unit,
      axisLabel: {
        formatter: `{value} ${chartData.unit}`
      }
    },
    
    // 系列配置 - 实现多组数据对比显示
    series: chartData.series
  }
  
  chart.setOption(option)
  
  // 添加窗口大小变化监听，实现响应式设计
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

// 根据选择的性能指标获取数据
const getPerformanceIndicatorData = (indicator: string) => {
  // 生成模拟时间数据
  const generateTimeData = (days: number) => {
    const data = []
    const now = new Date()
    for (let i = -days; i <= 0; i++) {
      const date = new Date(now)
      date.setDate(date.getDate() + i)
      data.push(date.toLocaleDateString('zh-CN', {month: '2-digit', day: '2-digit'}))
    }
    return data
  }
  
  // 生成模拟性能数据
  const generateMockData = (base: number, variation: number, count: number, trend: number) => {
    const data = []
    for (let i = 0; i < count; i++) {
      const value = base + Math.random() * variation + (trend * i)
      data.push(value.toFixed(2))
    }
    return data
  }
  
  const timeData = generateTimeData(30) // 30天数据
  const dataCount = timeData.length
  
  switch (indicator) {
    case 'pressure':
      return {
        title: '设备压力变化趋势',
        unit: 'bar',
        legendData: ['当前压力', '平均压力', '压力阈值'],
        timeData,
        series: [
          {
            name: '当前压力',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            data: generateMockData(1.2, 0.3, dataCount, 0.005),
            itemStyle: {
              color: '#1890ff'
            },
            lineStyle: {
              width: 3
            },
            emphasis: {
              focus: 'series',
              itemStyle: {
                borderWidth: 2,
                borderColor: '#fff',
                shadowBlur: 10,
                shadowColor: 'rgba(24, 144, 255, 0.6)'
              }
            }
          },
          {
            name: '平均压力',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 4,
            data: generateMockData(1.15, 0.1, dataCount, 0.003),
            itemStyle: {
              color: '#52c41a'
            },
            lineStyle: {
              width: 2
            }
          },
          {
            name: '压力阈值',
            type: 'line',
            data: Array(dataCount).fill(1.5),
            itemStyle: {
              color: '#f5222d'
            },
            lineStyle: {
              width: 2,
              type: 'dashed'
            },
            symbol: 'none'
          }
        ]
      }
    case 'vibration':
      return {
        title: '设备振动幅度变化趋势',
        unit: 'mm/s',
        legendData: ['X轴振动', 'Y轴振动', 'Z轴振动'],
        timeData,
        series: [
          {
            name: 'X轴振动',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 4,
            data: generateMockData(0.8, 0.2, dataCount, 0.002),
            itemStyle: {
              color: '#1890ff'
            },
            lineStyle: {
              width: 2
            }
          },
          {
            name: 'Y轴振动',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 4,
            data: generateMockData(0.7, 0.2, dataCount, 0.003),
            itemStyle: {
              color: '#52c41a'
            },
            lineStyle: {
              width: 2
            }
          },
          {
            name: 'Z轴振动',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 4,
            data: generateMockData(0.6, 0.15, dataCount, 0.001),
            itemStyle: {
              color: '#faad14'
            },
            lineStyle: {
              width: 2
            }
          }
        ]
      }
    case 'energy':
      return {
        title: '设备能耗监测趋势',
        unit: 'kWh',
        legendData: ['日耗电量', '峰值能耗', '平均能耗'],
        timeData,
        series: [
          {
            name: '日耗电量',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            data: generateMockData(240, 30, dataCount, -1),
            itemStyle: {
              color: '#1890ff'
            },
            lineStyle: {
              width: 3
            },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                {offset: 0, color: 'rgba(24, 144, 255, 0.3)'},
                {offset: 1, color: 'rgba(24, 144, 255, 0.05)'}
              ])
            }
          },
          {
            name: '峰值能耗',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 4,
            data: generateMockData(350, 40, dataCount, -1.5),
            itemStyle: {
              color: '#f5222d'
            },
            lineStyle: {
              width: 2
            }
          },
          {
            name: '平均能耗',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 4,
            data: generateMockData(200, 25, dataCount, -0.8),
            itemStyle: {
              color: '#52c41a'
            },
            lineStyle: {
              width: 2
            }
          }
        ]
      }
    case 'temperature':
    default:
      return {
        title: '设备温度变化趋势',
        unit: '℃',
        legendData: ['绕组温度', '油顶温度', '环境温度'],
        timeData,
        series: [
          {
            name: '绕组温度',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
            data: generateMockData(85, 10, dataCount, 0.1),
            itemStyle: {
              color: '#f5222d'
            },
            lineStyle: {
              width: 3
            },
            emphasis: {
              focus: 'series',
              itemStyle: {
                borderWidth: 2,
                borderColor: '#fff',
                shadowBlur: 10,
                shadowColor: 'rgba(245, 34, 45, 0.6)'
              }
            }
          },
          {
            name: '油顶温度',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 4,
            data: generateMockData(75, 8, dataCount, 0.08),
            itemStyle: {
              color: '#faad14'
            },
            lineStyle: {
              width: 2
            }
          },
          {
            name: '环境温度',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 4,
            data: generateMockData(30, 5, dataCount, 0.02),
            itemStyle: {
              color: '#52c41a'
            },
            lineStyle: {
              width: 2
            }
          }
        ]
      }
  }
}

// 初始化三阶段预测对比图表
const initForecastComparisonChart = () => {
  if (!forecastComparisonChartRef.value) return
  
  const chart = echarts.init(forecastComparisonChartRef.value)
  
  // 获取当前选择的预测指标数据
  const chartData = getForecastComparisonData(selectedForecastIndicator.value)
  
  const option = {
    // 标题配置
    title: {
      text: chartData.title,
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'normal'
      }
    },
    
    // 提示框配置
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#6a7985'
        }
      },
      formatter: function(params: any) {
        let result = params[0].name + '<br/>'
        params.forEach((param: any) => {
          result += `${param.marker}${param.seriesName}: ${param.value}${chartData.unit}<br/>`
        })
        return result
      }
    },
    
    // 图例配置
    legend: {
      data: ['短期预测', '中期预测', '长期预测'],
      top: 30
    },
    
    // 工具栏配置 - 提供缩放和数据范围调整功能
    toolbox: {
      feature: {
        dataZoom: {
          yAxisIndex: 'none'
        },
        dataView: {
          readOnly: false
        },
        restore: {},
        saveAsImage: {}
      },
      top: 5
    },
    
    // 网格配置
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true
    },
    
    // 数据缩放配置 - 实现高性能大数据量交互
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100
      },
      {
        start: 0,
        end: 100,
        handleIcon: 'M10.7,11.9v-1.3H9.3v1.3c-4.9,0.3-8.8,4.4-8.8,9.4c0,5,3.9,9.1,8.8,9.4v1.3h1.3v-1.3c4.9-0.3,8.8-4.4,8.8-9.4C19.5,16.3,15.6,12.2,10.7,11.9z M13.3,24.4H6.7V23h6.6V24.4z M13.3,19.6H6.7v-1.4h6.6V19.6z',
        handleSize: '80%',
        handleStyle: {
          color: '#fff',
          shadowBlur: 3,
          shadowColor: 'rgba(0, 0, 0, 0.6)',
          shadowOffsetX: 2,
          shadowOffsetY: 2
        }
      }
    ],
    
    // X轴配置
    xAxis: {
      type: 'category',
      boundaryGap: false,
      name: '时间',
      data: chartData.timeData,
      axisLabel: {
        interval: Math.floor(chartData.timeData.length / 10), // 智能调整标签密度
        rotate: 45
      }
    },
    
    // Y轴配置
    yAxis: {
      type: 'value',
      name: chartData.unit,
      axisLabel: {
        formatter: `{value} ${chartData.unit}`
      },
      min: chartData.minValue,
      max: chartData.maxValue
    },
    
    // 系列配置 - 实现三个预测阶段的对比显示
    series: [
      {
        name: '短期预测',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: chartData.shortTermData,
        itemStyle: {
          color: '#1890ff'
        },
        lineStyle: {
          width: 3
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            borderWidth: 2,
            borderColor: '#fff',
            shadowBlur: 10,
            shadowColor: 'rgba(24, 144, 255, 0.6)'
          }
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {offset: 0, color: 'rgba(24, 144, 255, 0.3)'},
            {offset: 1, color: 'rgba(24, 144, 255, 0.05)'}
          ])
        }
      },
      {
        name: '中期预测',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: chartData.midTermData,
        itemStyle: {
          color: '#52c41a'
        },
        lineStyle: {
          width: 3,
          type: 'dashed'
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            borderWidth: 2,
            borderColor: '#fff',
            shadowBlur: 10,
            shadowColor: 'rgba(82, 196, 26, 0.6)'
          }
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {offset: 0, color: 'rgba(82, 196, 26, 0.3)'},
            {offset: 1, color: 'rgba(82, 196, 26, 0.05)'}
          ])
        }
      },
      {
        name: '长期预测',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: chartData.longTermData,
        itemStyle: {
          color: '#faad14'
        },
        lineStyle: {
          width: 3,
          type: 'dotted'
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            borderWidth: 2,
            borderColor: '#fff',
            shadowBlur: 10,
            shadowColor: 'rgba(250, 173, 20, 0.6)'
          }
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {offset: 0, color: 'rgba(250, 173, 20, 0.3)'},
            {offset: 1, color: 'rgba(250, 173, 20, 0.05)'}
          ])
        }
      }
    ]
  }
  
  chart.setOption(option)
  
  // 添加窗口大小变化监听，实现响应式设计
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

// 根据选择的预测指标获取三阶段对比数据
const getForecastComparisonData = (indicator: string) => {
  // 生成模拟时间数据 - 覆盖短期(小时)、中期(天)、长期(月)三个阶段
  const generateTimeData = () => {
    const data = []
    // 添加小时级数据（短期）
    for (let i = 0; i <= 24; i += 2) {
      data.push(`${i}小时`)
    }
    // 添加天级数据（中期）
    for (let i = 1; i <= 7; i++) {
      data.push(`${i}天`)
    }
    // 添加月级数据（长期）
    for (let i = 1; i <= 3; i++) {
      data.push(`${i}月`)
    }
    return data
  }
  
  // 生成模拟预测数据
  const generateMockData = (base: number, variation: number, count: number, trend: number) => {
    const data = []
    for (let i = 0; i < count; i++) {
      // 为了确保不同阶段的数据有合理的趋势和区分度
      // 根据索引调整基础值，模拟实际预测的特点
      let adjustedBase = base
      if (i < 13) { // 短期阶段
        adjustedBase = base * 0.5
      } else if (i < 20) { // 中期阶段
        adjustedBase = base * 0.8
      } else { // 长期阶段
        adjustedBase = base
      }
      const value = adjustedBase + Math.random() * variation + (trend * i)
      data.push(value.toFixed(2))
    }
    return data
  }
  
  const timeData = generateTimeData()
  const dataCount = timeData.length
  
  switch (indicator) {
    case 'healthIndex':
      return {
        title: '设备健康度三阶段预测对比',
        unit: '%',
        timeData,
        // 健康度随时间推移呈下降趋势
        shortTermData: generateMockData(95, 2, dataCount, -0.05),
        midTermData: generateMockData(90, 3, dataCount, -0.2),
        longTermData: generateMockData(85, 4, dataCount, -0.5),
        minValue: 60,
        maxValue: 100
      }
    case 'confidenceLevel':
      return {
        title: '预测置信度三阶段预测对比',
        unit: '%',
        timeData,
        // 置信度随预测时间增长而降低
        shortTermData: generateMockData(95, 1, dataCount, -0.1),
        midTermData: generateMockData(85, 2, dataCount, -0.3),
        longTermData: generateMockData(75, 3, dataCount, -0.4),
        minValue: 60,
        maxValue: 100
      }
    case 'faultProbability':
    default:
      return {
        title: '故障概率三阶段预测对比',
        unit: '%',
        timeData,
        // 故障概率随时间推移呈上升趋势
        shortTermData: generateMockData(5, 1, dataCount, 0.05),
        midTermData: generateMockData(10, 2, dataCount, 0.2),
        longTermData: generateMockData(15, 3, dataCount, 0.5),
        minValue: 0,
        maxValue: 50
      }
  }
}

// 修复：删除重复的getPredictorData函数定义

// 更新短期预测图表，支持指标切换
const initShortTermChart = () => {
  if (!shortTermChartRef.value) return
  
  const chart = echarts.init(shortTermChartRef.value)
  let series = []
  
  if (shortTermPredictor.value === 'discharge') {
    series = [
      {
        name: '局部放电量',
        type: 'line',
        data: [350, 360, 375, 385, 400],
        smooth: true,
        itemStyle: { color: '#1890ff' }
      }
    ]
  } else if (shortTermPredictor.value === 'temperature') {
    series = [
      {
        name: '热点温度',
        type: 'line',
        data: [85, 87, 89, 91, 93],
        smooth: true,
        itemStyle: { color: '#f5222d' }
      }
    ]
  }
  
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: series.map(s => s.name) },
    xAxis: {
      type: 'category',
      data: ['0分钟', '15分钟', '30分钟', '45分钟', '60分钟']
    },
    yAxis: {
      type: 'value',
      name: shortTermPredictor.value === 'discharge' ? '局部放电量(pC)' : '温度(°C)'
    },
    series: series
  })
  
  window.addEventListener('resize', () => chart.resize())
}

// 初始化短期故障风险分布饼图
const initShortTermRiskDistribution = () => {
  if (!shortTermRiskDistributionRef.value) return
  
  const chart = echarts.init(shortTermRiskDistributionRef.value)
  chart.setOption({
    tooltip: { trigger: 'item' },
    legend: {
      orient: 'vertical',
      left: 'left'
    },
    series: [{
      name: '故障风险分布',
      type: 'pie',
      radius: '60%',
      data: [
        { value: 85, name: '正常运行' },
        { value: 10, name: '轻微风险' },
        { value: 5, name: '高风险' }
      ],
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }]
  })
  
  window.addEventListener('resize', () => chart.resize())
}

// 初始化短期多场景预测曲线
const initShortTermMultiScenarioChart = () => {
  if (!shortTermMultiScenarioChartRef.value) return
  
  const chart = echarts.init(shortTermMultiScenarioChartRef.value)
  const data = getPredictorData(shortTermPredictor.value)
  
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['最佳情况', '最可能情况', '最坏情况'] },
    xAxis: {
      type: 'category',
      data: data.timeData
    },
    yAxis: {
      type: 'value',
      name: shortTermPredictor.value === 'discharge' ? '局部放电量(pC)' : '温度(°C)'
    },
    series: [
      {
        name: '最佳情况',
        type: 'line',
        data: data.bestCaseData,
        smooth: true,
        itemStyle: { color: '#52c41a' }
      },
      {
        name: '最可能情况',
        type: 'line',
        data: data.mostLikelyData,
        smooth: true,
        itemStyle: { color: '#1890ff' }
      },
      {
        name: '最坏情况',
        type: 'line',
        data: data.worstCaseData,
        smooth: true,
        itemStyle: { color: '#f5222d' }
      }
    ]
  })
  
  window.addEventListener('resize', () => chart.resize())
}

// 更新中期预测图表，支持指标切换
const initMidTermChart = () => {
  if (!midTermChartRef.value) return
  
  const chart = echarts.init(midTermChartRef.value)
  let series = []
  
  if (midTermPredictor.value === 'h2') {
    series = [
      {
        name: '油中H₂含量',
        type: 'line',
        data: [85, 90, 98, 105, 115, 125, 135],
        smooth: true,
        itemStyle: { color: '#1890ff' }
      }
    ]
  } else if (midTermPredictor.value === 'c2h2') {
    series = [
      {
        name: '油中C₂H₂含量',
        type: 'line',
        data: [2, 2.1, 2.3, 2.5, 2.8, 3.2, 3.5],
        smooth: true,
        itemStyle: { color: '#52c41a' }
      }
    ]
  }
  
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: series.map(s => s.name) },
    xAxis: {
      type: 'category',
      data: ['第1天', '第2天', '第3天', '第4天', '第5天', '第6天', '第7天']
    },
    yAxis: {
      type: 'value',
      name: '含量(ppm)'
    },
    series: series
  })
  
  window.addEventListener('resize', () => chart.resize())
}

// 初始化中期预测周期对比曲线
const initMidTermCycleChart = () => {
  if (!midTermCycleChartRef.value) return
  
  const chart = echarts.init(midTermCycleChartRef.value)
  chart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: { backgroundColor: '#6a7985' }
      }
    },
    legend: { data: ['短期预测', '中期预测', '长期预测'] },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      name: '时间范围',
      data: ['1小时', '1天', '3天', '7天', '1个月', '2个月', '3个月']
    },
    yAxis: [
      {
        type: 'value',
        name: '预测准确率(%)',
        min: 80,
        max: 100
      },
      {
        type: 'value',
        name: '预警提前量(小时)',
        min: 0,
        max: 1000
      }
    ],
    series: [
      {
        name: '短期预测',
        type: 'line',
        stack: '总量',
        areaStyle: { opacity: 0.3 },
        emphasis: { focus: 'series' },
        data: [
          {value: 93.5, symbolSize: 10},
          {value: null},
          {value: null},
          {value: null},
          {value: null},
          {value: null},
          {value: null}
        ]
      },
      {
        name: '中期预测',
        type: 'line',
        stack: '总量',
        areaStyle: { opacity: 0.3 },
        emphasis: { focus: 'series' },
        data: [
          {value: null},
          {value: 89.2, symbolSize: 10},
          {value: 89.5, symbolSize: 10},
          {value: 89.8, symbolSize: 10},
          {value: null},
          {value: null},
          {value: null}
        ]
      },
      {
        name: '长期预测',
        type: 'line',
        stack: '总量',
        areaStyle: { opacity: 0.3 },
        emphasis: { focus: 'series' },
        data: [
          {value: null},
          {value: null},
          {value: null},
          {value: null},
          {value: 86.7, symbolSize: 10},
          {value: 87.5, symbolSize: 10},
          {value: 88.0, symbolSize: 10}
        ]
      }
    ]
  })
  
  window.addEventListener('resize', () => chart.resize())
}

// 更新长期预测图表，支持指标切换
const initLongTermChart = () => {
  if (!longTermChartRef.value) return
  
  const chart = echarts.init(longTermChartRef.value)
  let series = []
  
  if (longTermPredictor.value === 'insulation') {
    series = [
      {
        name: '绕组绝缘寿命剩余',
        type: 'line',
        data: [72, 68, 64, 60],
        smooth: true,
        itemStyle: { color: '#1890ff' },
        areaStyle: { opacity: 0.3 }
      }
    ]
  } else if (longTermPredictor.value === 'degradation') {
    series = [
      {
        name: '油质劣化指数',
        type: 'line',
        data: [65, 68, 72, 75],
        smooth: true,
        itemStyle: { color: '#faad14' },
        areaStyle: { opacity: 0.3 }
      }
    ]
  }
  
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: series.map(s => s.name) },
    xAxis: {
      type: 'category',
      data: ['当前', '1个月', '2个月', '3个月']
    },
    yAxis: {
      type: 'value',
      name: '%'
    },
    series: series
  })
  
  window.addEventListener('resize', () => chart.resize())
}

// 初始化长期三阶段预测对比曲线
const initLongTermComparisonChart = () => {
  if (!longTermComparisonChartRef.value) return
  
  const chart = echarts.init(longTermComparisonChartRef.value)
  const chartData = getForecastComparisonData(selectedForecastIndicator.value)
  
  chart.setOption({
    title: {
      text: '三阶段预测对比分析',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: { backgroundColor: '#6a7985' }
      }
    },
    legend: {
      data: ['短期预测', '中期预测', '长期预测'],
      bottom: 0
    },
    toolbox: {
      feature: {
        saveAsImage: {}
      }
    },
    dataZoom: [
      {
        type: 'inside',
        start: 0,
        end: 100
      },
      {
        start: 0,
        end: 100
      }
    ],
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: chartData.timeData
    },
    yAxis: {
      type: 'value',
      name: selectedForecastIndicator.value === 'faultProbability' ? '故障概率(%)' : '健康度(%)'
    },
    series: [
      {
        name: '短期预测',
        type: 'line',
        smooth: true,
        data: chartData.shortTermData,
        itemStyle: { color: '#1890ff' },
        lineStyle: { width: 3 },
        emphasis: {
          focus: 'series'
        },
        areaStyle: {
          opacity: 0.3,
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(24, 144, 255, 0.8)' },
            { offset: 1, color: 'rgba(24, 144, 255, 0.2)' }
          ])
        }
      },
      {
        name: '中期预测',
        type: 'line',
        smooth: true,
        data: chartData.midTermData,
        itemStyle: { color: '#52c41a' },
        lineStyle: {
          width: 3,
          type: 'dashed'
        },
        emphasis: {
          focus: 'series'
        },
        areaStyle: {
          opacity: 0.3,
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(82, 196, 26, 0.8)' },
            { offset: 1, color: 'rgba(82, 196, 26, 0.2)' }
          ])
        }
      },
      {
        name: '长期预测',
        type: 'line',
        smooth: true,
        data: chartData.longTermData,
        itemStyle: { color: '#faad14' },
        lineStyle: {
          width: 3,
          type: 'dotted'
        },
        emphasis: {
          focus: 'series'
        },
        areaStyle: {
          opacity: 0.3,
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(250, 173, 20, 0.8)' },
            { offset: 1, color: 'rgba(250, 173, 20, 0.2)' }
          ])
        }
      }
    ]
  })
  
  window.addEventListener('resize', () => chart.resize())
}

// 初始化现有图表函数，适配新的响应式设计
const initChartResize = () => {
  // 重新初始化基础图表
  if (shortTermChartRef.value) {
    initShortTermChart()
  }
  if (midTermChartRef.value) {
    initMidTermChart()
  }
  if (longTermChartRef.value) {
    initLongTermChart()
  }
}

// 监听窗口大小变化
window.addEventListener('resize', initChartResize)
</script>

<style scoped>
.page { padding: 12px; }
.chart { height: 240px; }
.large-chart { height: 400px; }
.main-card { margin-bottom: 20px; }
.header-buttons {
  display: flex;
  gap: 10px;
}
.header-buttons .el-button {
  margin-right: 10px;
}
.scenario-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
  padding: 10px 0;
}
.scenario-item {
  display: flex;
  align-items: center;
  padding: 10px;
  background-color: #f8f9fa;
  border-radius: 6px;
  transition: all 0.3s ease;
}
.scenario-item:hover {
  background-color: #e6f7ff;
  transform: translateX(5px);
}
.scenario-icon {
  font-size: 20px;
  color: #1890ff;
  margin-right: 15px;
}

/* 预测指标样式 */
.forecast-metrics {
  padding: 10px 0;
}
.metric-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 10px;
}
.metric-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
}
.metric-unit {
  font-size: 12px;
  color: #666;
  margin-bottom: 5px;
}
.metric-status {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: bold;
}
.metric-status.normal {
  background-color: #f0f9ff;
  color: #1890ff;
}
.metric-status.warning {
  background-color: #fff7e6;
  color: #faad14;
}
.metric-status.abnormal {
  background-color: #fff2f0;
  color: #f5222d;
}

/* 预测部分布局 - 曲线显示在右边后方 */
.forecast-section {
  position: relative;
  display: flex;
  align-items: flex-start;
  gap: 0;
  min-height: 300px;
}

.forecast-metrics-container {
  width: 45%;
  z-index: 2;
  background-color: #ffffff;
  padding: 10px;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

/* 故障风险分布样式 */
.short-term-risk-distribution {
  margin-top: 20px;
  background-color: #ffffff;
  padding: 15px;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.short-term-risk-distribution h4 {
  margin: 0 0 15px 0;
  color: #333;
  font-size: 16px;
}

.risk-chart {
  width: 100%;
  height: 250px;
}

/* 预测图表容器 */
.forecast-chart-container {
  width: 70%;
  z-index: 1;
  transform: translateX(-15%);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 图表头部 */
.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 15px;
  background-color: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 5px;
}

.chart-header span:first-child {
  font-weight: bold;
  color: #333;
  font-size: 14px;
}

/* 场景图例 */
.scenario-legend {
  display: flex;
  gap: 15px;
  font-size: 12px;
}

.scenario-legend span {
  display: flex;
  align-items: center;
  gap: 5px;
}

.scenario-icon {
  display: inline-block;
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.scenario-icon.best {
  background-color: #52c41a;
}

.scenario-icon.likely {
  background-color: #1890ff;
}

.scenario-icon.worst {
  background-color: #f5222d;
}

.scenario-icon.short {
  background-color: #1890ff;
}

.scenario-icon.mid {
  background-color: #52c41a;
}

.scenario-icon.long {
  background-color: #faad14;
}

/* 多场景图表容器 */
.multi-scenario-chart-container {
  margin-top: 10px;
}

/* 预测图表 */
.forecast-chart {
  width: 100%;
  height: 300px;
  background-color: rgba(255, 255, 255, 0.95);
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .forecast-section {
    flex-direction: column;
  }
  
  .forecast-metrics-container {
    width: 100%;
    margin-bottom: 15px;
  }
  
  .forecast-chart-container {
    width: 100%;
    transform: none;
  }
  
  .forecast-chart {
    position: static;
    width: 100%;
    transform: none;
    margin-top: -10px;
  }
  
  .scenario-legend {
    flex-wrap: wrap;
  }
}

@media (max-width: 768px) {
  .forecast-chart-container {
    width: 100%;
    transform: none;
  }
  
  .forecast-chart {
    height: 250px;
  }
  
  .metric-value {
    font-size: 20px;
  }
  
  .chart-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .scenario-legend {
    flex-wrap: wrap;
    gap: 10px;
    width: 100%;
  }
  
  .risk-chart {
    height: 200px;
  }
}

/* 图像预览样式 */
.simple-image-generation {
  padding: 10px;
}

.preview-container {
  width: 100%;
  min-height: 300px;
  display: flex;
  flex-direction: column;
}

.preview-image-wrapper {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f5f5;
  border-radius: 4px;
  overflow: hidden;
  padding: 20px;
}

.preview-image {
  max-width: 100%;
  max-height: 400px;
  object-fit: contain;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.preview-placeholder {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background-color: #f5f5f5;
  border-radius: 4px;
  color: #909399;
}

.placeholder-icon {
  font-size: 64px;
  margin-bottom: 10px;
}

.analysis-result {
  margin-top: 15px;
}
</style>