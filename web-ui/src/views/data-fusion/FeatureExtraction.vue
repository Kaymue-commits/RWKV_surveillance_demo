<template>
  <div class="page">
    <el-row :gutter="12">
      <!-- 左侧参数配置区域 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>特征提取配置</span>
              <el-button size="small" type="primary" text @click="resetConfig">重置</el-button>
            </div>
          </template>

          <el-form label-width="120px" :model="extractConfig" style="margin-bottom: 16px;">
            <el-form-item label="特征提取方式">
              <el-radio-group v-model="extractConfig.extractionMethod" @change="onExtractionMethodChange">
                <el-radio-button label="rule_based">基于规则</el-radio-button>
                <el-radio-button label="ai_based">AI智能推理</el-radio-button>
              </el-radio-group>
            </el-form-item>
            
            <!-- 基于规则的配置 -->
            <template v-if="extractConfig.extractionMethod === 'rule_based'">
              <el-form-item label="温度阈值设置">
                <el-row :gutter="16">
                  <el-col :span="11">
                    <div>最低温度 (°C)</div>
                    <el-input-number v-model="extractConfig.ruleConfig.temperatureMin" :min="-50" :max="200" :step="0.5" />
                  </el-col>
                  <el-col :span="11">
                    <div>最高温度 (°C)</div>
                    <el-input-number v-model="extractConfig.ruleConfig.temperatureMax" :min="-50" :max="200" :step="0.5" />
                  </el-col>
                </el-row>
              </el-form-item>
              
              <el-form-item label="湿度范围设置">
                <el-row :gutter="16">
                  <el-col :span="11">
                    <div>最低湿度 (%)</div>
                    <el-input-number v-model="extractConfig.ruleConfig.humidityMin" :min="0" :max="100" :step="1" />
                  </el-col>
                  <el-col :span="11">
                    <div>最高湿度 (%)</div>
                    <el-input-number v-model="extractConfig.ruleConfig.humidityMax" :min="0" :max="100" :step="1" />
                  </el-col>
                </el-row>
              </el-form-item>
              
              <el-form-item label="气体浓度阈值">
                <el-collapse>
                  <el-collapse-item title="氧气 (O₂)">
                    <el-row :gutter="16">
                      <el-col :span="11">
                        <div>最低浓度 (%)</div>
                        <el-input-number v-model="extractConfig.ruleConfig.oxygenMin" :min="0" :max="100" :step="0.1" />
                      </el-col>
                      <el-col :span="11">
                        <div>最高浓度 (%)</div>
                        <el-input-number v-model="extractConfig.ruleConfig.oxygenMax" :min="0" :max="100" :step="0.1" />
                      </el-col>
                    </el-row>
                  </el-collapse-item>
                  <el-collapse-item title="二氧化碳 (CO₂)">
                    <el-row :gutter="16">
                      <el-col :span="11">
                        <div>最低浓度 (ppm)</div>
                        <el-input-number v-model="extractConfig.ruleConfig.carbonDioxideMin" :min="0" :max="10000" :step="10" />
                      </el-col>
                      <el-col :span="11">
                        <div>最高浓度 (ppm)</div>
                        <el-input-number v-model="extractConfig.ruleConfig.carbonDioxideMax" :min="0" :max="10000" :step="10" />
                      </el-col>
                    </el-row>
                  </el-collapse-item>
                  <el-collapse-item title="一氧化碳 (CO)">
                    <el-row :gutter="16">
                      <el-col :span="11">
                        <div>最低浓度 (ppm)</div>
                        <el-input-number v-model="extractConfig.ruleConfig.carbonMonoxideMin" :min="0" :max="1000" :step="0.1" />
                      </el-col>
                      <el-col :span="11">
                        <div>最高浓度 (ppm)</div>
                        <el-input-number v-model="extractConfig.ruleConfig.carbonMonoxideMax" :min="0" :max="1000" :step="0.1" />
                      </el-col>
                    </el-row>
                  </el-collapse-item>
                </el-collapse>
              </el-form-item>
              
              <el-form-item label="变化率阈值设置">
                <el-form-item>
                  <div>温度变化率 (°C/分钟)</div>
                  <el-input-number v-model="extractConfig.ruleConfig.temperatureChangeRate" :min="0" :max="100" :step="0.1" />
                </el-form-item>
                <el-form-item>
                  <div>气体浓度变化率 (%)</div>
                  <el-input-number v-model="extractConfig.ruleConfig.gasChangeRate" :min="0" :max="100" :step="0.1" />
                </el-form-item>
              </el-form-item>
            </template>
            
            <!-- 基于AI的配置 -->
            <template v-if="extractConfig.extractionMethod === 'ai_based'">
              <el-form-item label="AI模型选择">
                <el-select v-model="extractConfig.aiConfig.modelType" style="width: 100%;">
                  <el-option label="深度学习模型" value="deep_learning" />
                  <el-option label="机器学习模型" value="machine_learning" />
                  <el-option label="混合模型" value="hybrid" />
                </el-select>
              </el-form-item>
              
              <el-form-item label="模型推理精度">
                <el-slider v-model="extractConfig.aiConfig.inferencePrecision" :min="80" :max="99" :step="0.5" />
                <span style="margin-left:8px">{{ extractConfig.aiConfig.inferencePrecision }}%</span>
              </el-form-item>
              
              <el-form-item label="特征重要性阈值">
                <el-slider v-model="extractConfig.aiConfig.featureImportanceThreshold" :min="0" :max="1" :step="0.05" />
                <span style="margin-left:8px">{{ extractConfig.aiConfig.featureImportanceThreshold.toFixed(2) }}</span>
              </el-form-item>
              
              <el-form-item label="启用多模态融合">
                <el-switch v-model="extractConfig.aiConfig.enableMultimodal" />
              </el-form-item>
              
              <el-form-item label="置信度阈值">
                <el-slider v-model="extractConfig.aiConfig.confidenceThreshold" :min="0" :max="100" :step="1" />
                <span style="margin-left:8px">{{ extractConfig.aiConfig.confidenceThreshold }}%</span>
              </el-form-item>
              
              <el-form-item>
                <el-checkbox v-model="extractConfig.aiConfig.enableExplainableAI">启用可解释AI</el-checkbox>
              </el-form-item>
            </template>
            
            <el-form-item label="图像特征提取">
              <el-checkbox-group v-model="extractConfig.imageFeatures">
                <el-checkbox label="surface_defect">表面缺陷</el-checkbox>
                <el-checkbox label="temperature_anomaly">温度异常</el-checkbox>
                <el-checkbox label="partial_discharge">局部放电</el-checkbox>
                <el-checkbox label="deformation">变形检测</el-checkbox>
              </el-checkbox-group>
            </el-form-item>
            
            <el-form-item label="图像处理耗时">
              <el-input-number v-model="extractConfig.imageProcessTimeLimit" :min="10" :max="200" :step="10" />
              <span style="margin-left:8px">ms/帧</span>
            </el-form-item>
            
            <el-form-item label="传感器特征提取">
              <el-checkbox-group v-model="extractConfig.sensorFeatures">
                <el-checkbox label="gas_rate">气体含量变化率</el-checkbox>
                <el-checkbox label="temperature_trend">温度波动规律</el-checkbox>
                <el-checkbox label="pressure_fluctuation">压力波动</el-checkbox>
                <el-checkbox label="vibration_pattern">振动模式</el-checkbox>
              </el-checkbox-group>
            </el-form-item>
            
            <el-form-item label="传感器处理耗时">
              <el-input-number v-model="extractConfig.sensorProcessTimeLimit" :min="10" :max="100" :step="5" />
              <span style="margin-left:8px">ms/条</span>
            </el-form-item>
            
            <el-form-item label="数据清洗模式">
              <el-select v-model="extractConfig.cleaningMode" style="width: 100%;">
                <el-option label="异常值剔除" value="remove_outliers" />
                <el-option label="缺失值补全" value="fill_missing" />
                <el-option label="完整清洗流程" value="full_cleaning" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="清洗完整性要求">
              <el-slider v-model="extractConfig.integrityRequirement" :min="90" :max="99.9" :step="0.1" />
              <span style="margin-left:8px">%</span>
            </el-form-item>
          </el-form>

          <div class="operation-buttons">
            <el-button type="primary" @click="applyExtractConfig">应用配置</el-button>
            <el-button @click="saveExtractConfig">保存配置</el-button>
            <el-button @click="loadExtractConfig">加载配置</el-button>
          </div>
        </el-card>

        <el-card style="margin-top:12px" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>特征融合配置</span>
              <el-tag :type="fusionStatus === 'active' ? 'success' : 'info'" :effect="'dark'">
                {{ fusionStatusText }}
              </el-tag>
            </div>
          </template>

          <el-form label-width="120px" :model="fusionConfig" style="margin-bottom: 16px;">
            <el-form-item label="融合算法">
              <el-select v-model="fusionConfig.algorithm" style="width: 100%;">
                <el-option label="注意力机制" value="attention" />
                <el-option label="加权平均" value="weighted" />
                <el-option label="Dempster-Shafer" value="dempster_shafer" />
                <el-option label="深度学习融合" value="deep_learning" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="图像数据权重">
              <el-slider v-model="fusionConfig.visionWeight" :min="0" :max="100" :step="1" />
              <span style="margin-left:8px">{{ fusionConfig.visionWeight }}%</span>
            </el-form-item>
            
            <el-form-item label="传感器数据权重">
              <el-slider v-model="fusionConfig.sensorWeight" :min="0" :max="100" :step="1" />
              <span style="margin-left:8px">{{ fusionConfig.sensorWeight }}%</span>
            </el-form-item>
            
            <el-form-item label="融合频率要求">
              <el-input-number v-model="fusionConfig.fusionFrequency" :min="1" :max="10" :step="0.5" />
              <span style="margin-left:8px">次/秒</span>
            </el-form-item>
            
            <el-form-item label="准确率要求">
              <el-slider v-model="fusionConfig.accuracyRequirement" :min="85" :max="99" :step="0.5" />
              <span style="margin-left:8px">%</span>
            </el-form-item>
            
            <el-form-item>
              <el-checkbox v-model="fusionConfig.dynamicWeightAdjustment">启用动态权重调整</el-checkbox>
            </el-form-item>
          </el-form>

          <div class="operation-buttons">
            <el-button type="primary" @click="applyFusionConfig">应用配置</el-button>
            <el-button @click="saveFusionConfig">保存配置</el-button>
            <el-button @click="loadFusionConfig">加载配置</el-button>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧数据展示区域 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>特征提取与融合监控</span>
              <div>
                <el-tag v-if="isProcessing" type="warning" effect="dark">处理中</el-tag>
                <el-button size="small" type="primary" @click="startProcessing" :disabled="isProcessing">开始处理</el-button>
                <el-button size="small" @click="stopProcessing" :disabled="!isProcessing">停止处理</el-button>
              </div>
            </div>
          </template>
          
          <el-tabs v-model="activeTab" type="border-card">
            <el-tab-pane label="特征提取状态">
              <el-table :data="featureExtractionStatus" height="300" size="small" border>
                <el-table-column prop="featureType" label="特征类型" width="120" />
                <el-table-column prop="sourceType" label="来源类型" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.sourceType === '图像' ? 'primary' : 'success'" :effect="'dark'">
                      {{ scope.row.sourceType }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="processTime" label="处理耗时(ms)" width="120" />
                <el-table-column prop="extractionMethod" label="提取方式" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.extractionMethod === 'rule_based' ? 'primary' : 'info'" :effect="'dark'">
                      {{ scope.row.extractionMethod === 'rule_based' ? '规则' : 'AI' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="confidence" label="置信度" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.confidence" :format="() => `${scope.row.confidence}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="successRate" label="成功率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.successRate" :format="() => `${scope.row.successRate}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === '正常' ? 'success' : 'warning'" :effect="'dark'">
                      {{ scope.row.status }}
                    </el-tag>
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>

            <el-tab-pane label="数据清洗统计">
              <el-row :gutter="16" style="margin-bottom:16px;">
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">原始数据量</div>
                    <div class="metric-value">{{ cleaningStats.originalCount }}</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">清洗后数据量</div>
                    <div class="metric-value">{{ cleaningStats.cleanedCount }}</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">异常数据量</div>
                    <div class="metric-value">{{ cleaningStats.abnormalCount }}</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="metric-card">
                    <div class="metric-title">数据完整性</div>
                    <div class="metric-value">{{ cleaningStats.integrityRate }}%</div>
                  </div>
                </el-col>
              </el-row>
              
              <el-table :data="cleaningDetails" height="250" size="small" border>
                <el-table-column prop="dataType" label="数据类型" width="120" />
                <el-table-column prop="totalCount" label="总量" width="80" />
                <el-table-column prop="removedCount" label="剔除数" width="80" />
                <el-table-column prop="filledCount" label="补全数" width="80" />
                <el-table-column prop="integrityRate" label="完整性" width="100">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.integrityRate" :format="() => `${scope.row.integrityRate}%`" size="small" />
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>

            <el-tab-pane label="特征融合结果">
              <el-table :data="fusionResults" height="300" size="small" border>
                <el-table-column prop="objectId" label="对象ID" width="100" />
                <el-table-column prop="objectName" label="对象名称" width="150" />
                <el-table-column prop="primaryFeature" label="主要特征" width="150" />
                <el-table-column prop="fusionScore" label="融合得分" width="100" />
                <el-table-column prop="fusionConfidence" label="置信度" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.fusionConfidence" :format="() => `${scope.row.fusionConfidence}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="getTagType(scope.row.status)" :effect="'dark'">
                      {{ scope.row.status }}
                    </el-tag>
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>
          </el-tabs>
        </el-card>

        <!-- 性能指标展示 -->
        <el-card shadow="hover" style="margin-top:12px;">
          <template #header>
            <div class="card-header">
              <span>性能指标</span>
              <el-button size="small" type="primary" text @click="refreshMetrics">刷新</el-button>
            </div>
          </template>
          
          <el-row :gutter="16">
            <el-col :span="6">
              <div class="performance-metric">
                <div class="metric-label">平均处理耗时</div>
                <div class="metric-value">{{ performanceMetrics.avgProcessTime }} ms</div>
                <div class="metric-status" :class="performanceMetrics.processTimeStatus">
                  {{ performanceMetrics.processTimeStatus === 'normal' ? '正常' : '异常' }}
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="performance-metric">
                <div class="metric-label">融合准确率</div>
                <div class="metric-value">{{ performanceMetrics.fusionAccuracy }}%</div>
                <div class="metric-status" :class="performanceMetrics.accuracyStatus">
                  {{ performanceMetrics.accuracyStatus === 'normal' ? '正常' : '异常' }}
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="performance-metric">
                <div class="metric-label">当前融合频率</div>
                <div class="metric-value">{{ performanceMetrics.currentFrequency }} 次/秒</div>
                <div class="metric-status" :class="performanceMetrics.frequencyStatus">
                  {{ performanceMetrics.frequencyStatus === 'normal' ? '正常' : '异常' }}
                </div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="performance-metric">
                <div class="metric-label">CPU使用率</div>
                <div class="metric-value">{{ performanceMetrics.cpuUsage }}%</div>
                <div class="metric-status" :class="performanceMetrics.cpuUsageStatus">
                  {{ performanceMetrics.cpuUsageStatus === 'normal' ? '正常' : '异常' }}
                </div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'

// 特征提取配置
const extractConfig = reactive({
  extractionMethod: 'rule_based', // rule_based 或 ai_based
  ruleConfig: {
    // 温度阈值设置
    temperatureMin: 20,
    temperatureMax: 80,
    // 湿度范围设置
    humidityMin: 30,
    humidityMax: 75,
    // 气体浓度阈值
    oxygenMin: 18,
    oxygenMax: 22,
    carbonDioxideMin: 300,
    carbonDioxideMax: 1000,
    carbonMonoxideMin: 0,
    carbonMonoxideMax: 10,
    // 变化率阈值
    temperatureChangeRate: 5,
    gasChangeRate: 10
  },
  aiConfig: {
    modelType: 'deep_learning',
    inferencePrecision: 95,
    featureImportanceThreshold: 0.3,
    enableMultimodal: true,
    confidenceThreshold: 85,
    enableExplainableAI: true
  },
  imageFeatures: ['surface_defect', 'temperature_anomaly', 'partial_discharge'],
  imageProcessTimeLimit: 100,
  sensorFeatures: ['gas_rate', 'temperature_trend'],
  sensorProcessTimeLimit: 50,
  cleaningMode: 'full_cleaning',
  integrityRequirement: 99.5
})

// 特征融合配置
const fusionConfig = reactive({
  algorithm: 'attention',
  visionWeight: 60,
  sensorWeight: 40,
  fusionFrequency: 1,
  accuracyRequirement: 95,
  dynamicWeightAdjustment: true
})

// 响应式数据
const activeTab = ref('0')
const isProcessing = ref(false)
const fusionStatus = ref('active')
const fusionStatusText = ref('运行中')

// 特征提取状态
const featureExtractionStatus = ref([
  { featureType: '表面缺陷', sourceType: '图像', processTime: 85, successRate: 98.5, status: '正常', extractionMethod: 'rule_based', confidence: 95.2 },
  { featureType: '温度异常', sourceType: '图像', processTime: 72, successRate: 99.2, status: '正常', extractionMethod: 'ai_based', confidence: 97.8 },
  { featureType: '局部放电', sourceType: '图像', processTime: 93, successRate: 97.8, status: '正常', extractionMethod: 'ai_based', confidence: 96.5 },
  { featureType: '气体含量变化率', sourceType: '传感器', processTime: 35, successRate: 99.5, status: '正常', extractionMethod: 'rule_based', confidence: 98.7 },
  { featureType: '温度波动规律', sourceType: '传感器', processTime: 28, successRate: 99.8, status: '正常', extractionMethod: 'rule_based', confidence: 99.1 }
])

// 数据清洗统计
const cleaningStats = reactive({
  originalCount: 10000,
  cleanedCount: 9965,
  abnormalCount: 35,
  integrityRate: 99.7
})

// 数据清洗详情
const cleaningDetails = ref([
  { dataType: '图像数据', totalCount: 3000, removedCount: 12, filledCount: 0, integrityRate: 99.6 },
  { dataType: '温度数据', totalCount: 2000, removedCount: 5, filledCount: 8, integrityRate: 99.65 },
  { dataType: '压力数据', totalCount: 1500, removedCount: 8, filledCount: 4, integrityRate: 99.2 },
  { dataType: '气体数据', totalCount: 2000, removedCount: 3, filledCount: 10, integrityRate: 99.85 },
  { dataType: '振动数据', totalCount: 1500, removedCount: 7, filledCount: 0, integrityRate: 99.53 }
])

// 融合结果
const fusionResults = ref([
  { objectId: 'O001', objectName: '变压器A相套管', primaryFeature: '温度异常', fusionScore: 8.7, fusionConfidence: 96.5, status: '异常' },
  { objectId: 'O002', objectName: '变压器B相套管', primaryFeature: '正常', fusionScore: 2.3, fusionConfidence: 99.2, status: '正常' },
  { objectId: 'O003', objectName: '变压器C相套管', primaryFeature: '正常', fusionScore: 1.8, fusionConfidence: 98.7, status: '正常' },
  { objectId: 'O004', objectName: '断路器', primaryFeature: '局部放电', fusionScore: 6.2, fusionConfidence: 95.8, status: '异常' },
  { objectId: 'O005', objectName: '隔离开关', primaryFeature: '正常', fusionScore: 2.1, fusionConfidence: 97.9, status: '正常' }
])

// 性能指标
const performanceMetrics = reactive({
  avgProcessTime: '58.3',
  processTimeStatus: 'normal',
  fusionAccuracy: '96.8',
  accuracyStatus: 'normal',
  currentFrequency: '1.2',
  frequencyStatus: 'normal',
  cpuUsage: '32.5',
  cpuUsageStatus: 'normal'
})

// 监听权重变化，确保总和为100
watch(() => fusionConfig.visionWeight, (newValue) => {
  if (newValue + fusionConfig.sensorWeight !== 100) {
    fusionConfig.sensorWeight = 100 - newValue
  }
})

watch(() => fusionConfig.sensorWeight, (newValue) => {
  if (newValue + fusionConfig.visionWeight !== 100) {
    fusionConfig.visionWeight = 100 - newValue
  }
})

// 获取标签类型
function getTagType(status: string): string {
  switch (status) {
    case '正常':
      return 'success'
    case '异常':
      return 'danger'
    default:
      return 'warning'
  }
}

// 提取方式切换处理
function onExtractionMethodChange() {
  ElMessage.info(`已切换到${extractConfig.extractionMethod === 'rule_based' ? '基于规则' : 'AI智能推理'}特征提取模式`)
}

// 基于规则的特征提取
function performRuleBasedExtraction(data: any) {
  const results: any[] = []
  
  // 模拟基于规则的特征提取过程
  // 1. 温度规则匹配
  if (data.temperature) {
    const tempResult = {
      featureType: '温度异常检测',
      value: data.temperature,
      isAnomaly: data.temperature < extractConfig.ruleConfig.temperatureMin || 
                data.temperature > extractConfig.ruleConfig.temperatureMax,
      confidence: 95.5,
      ruleMatched: data.temperature < extractConfig.ruleConfig.temperatureMin ? '低于最低温度阈值' : 
                   data.temperature > extractConfig.ruleConfig.temperatureMax ? '高于最高温度阈值' : '正常温度范围'
    }
    results.push(tempResult)
  }
  
  // 2. 湿度规则匹配
  if (data.humidity) {
    const humidityResult = {
      featureType: '湿度异常检测',
      value: data.humidity,
      isAnomaly: data.humidity < extractConfig.ruleConfig.humidityMin || 
                data.humidity > extractConfig.ruleConfig.humidityMax,
      confidence: 96.2,
      ruleMatched: data.humidity < extractConfig.ruleConfig.humidityMin ? '低于最低湿度阈值' : 
                   data.humidity > extractConfig.ruleConfig.humidityMax ? '高于最高湿度阈值' : '正常湿度范围'
    }
    results.push(humidityResult)
  }
  
  // 3. 气体浓度规则匹配
  if (data.gasLevels) {
    // 氧气规则匹配
    if (data.gasLevels.oxygen !== undefined) {
      const oxygenResult = {
        featureType: '氧气浓度异常',
        value: data.gasLevels.oxygen,
        unit: '%',
        isAnomaly: data.gasLevels.oxygen < extractConfig.ruleConfig.oxygenMin || 
                   data.gasLevels.oxygen > extractConfig.ruleConfig.oxygenMax,
        confidence: 98.1,
        ruleMatched: data.gasLevels.oxygen < extractConfig.ruleConfig.oxygenMin ? '氧气浓度过低' : 
                     data.gasLevels.oxygen > extractConfig.ruleConfig.oxygenMax ? '氧气浓度过高' : '正常氧气浓度'
      }
      results.push(oxygenResult)
    }
    
    // 二氧化碳规则匹配
    if (data.gasLevels.carbonDioxide !== undefined) {
      const co2Result = {
        featureType: '二氧化碳浓度异常',
        value: data.gasLevels.carbonDioxide,
        unit: 'ppm',
        isAnomaly: data.gasLevels.carbonDioxide < extractConfig.ruleConfig.carbonDioxideMin || 
                   data.gasLevels.carbonDioxide > extractConfig.ruleConfig.carbonDioxideMax,
        confidence: 97.8,
        ruleMatched: data.gasLevels.carbonDioxide < extractConfig.ruleConfig.carbonDioxideMin ? '二氧化碳浓度过低' : 
                     data.gasLevels.carbonDioxide > extractConfig.ruleConfig.carbonDioxideMax ? '二氧化碳浓度过高' : '正常二氧化碳浓度'
      }
      results.push(co2Result)
    }
    
    // 一氧化碳规则匹配
    if (data.gasLevels.carbonMonoxide !== undefined) {
      const coResult = {
        featureType: '一氧化碳浓度异常',
        value: data.gasLevels.carbonMonoxide,
        unit: 'ppm',
        isAnomaly: data.gasLevels.carbonMonoxide < extractConfig.ruleConfig.carbonMonoxideMin || 
                   data.gasLevels.carbonMonoxide > extractConfig.ruleConfig.carbonMonoxideMax,
        confidence: 99.2,
        ruleMatched: data.gasLevels.carbonMonoxide < extractConfig.ruleConfig.carbonMonoxideMin ? '一氧化碳浓度过低' : 
                     data.gasLevels.carbonMonoxide > extractConfig.ruleConfig.carbonMonoxideMax ? '一氧化碳浓度过高' : '正常一氧化碳浓度'
      }
      results.push(coResult)
    }
  }
  
  return results
}

// 基于AI的特征提取
function performAIBasedExtraction(data: any) {
  const results: any[] = []
  
  // 模拟基于AI的特征提取过程
  // 1. 图像特征AI提取
  if (data.imageData) {
    const imageResult = {
      featureType: '图像AI智能分析',
      detectedFeatures: ['设备表面缺陷', '异常热点', '结构变形'],
      featureScores: {
        '设备表面缺陷': 0.87,
        '异常热点': 0.92,
        '结构变形': 0.35
      },
      confidence: extractConfig.aiConfig.inferencePrecision,
      modelUsed: extractConfig.aiConfig.modelType,
      isAnomaly: true,
      explanation: extractConfig.aiConfig.enableExplainableAI ? '基于深度学习模型识别，重点关注区域为设备左上部位的热点区域和右侧边缘的变形特征' : '无详细解释'
    }
    results.push(imageResult)
  }
  
  // 2. 传感器数据AI分析
  if (data.sensorData) {
    const sensorResult = {
      featureType: '传感器数据AI分析',
      timeSeriesFeatures: ['异常波动模式', '趋势偏离', '周期异常'],
      anomalySegments: [{
        timestamp: data.timestamp,
        duration: '15s',
        severity: 'high',
        confidence: 0.94
      }],
      confidence: extractConfig.aiConfig.inferencePrecision - 2 + Math.random() * 4,
      modelUsed: extractConfig.aiConfig.modelType,
      isAnomaly: true,
      explanation: extractConfig.aiConfig.enableExplainableAI ? 'AI模型检测到温度传感器数据出现非典型波动，结合历史数据模式判断为异常状态，特征重要性排序：趋势变化 > 波动幅度 > 频率变化' : '无详细解释'
    }
    results.push(sensorResult)
  }
  
  // 3. 多模态融合分析
  if (extractConfig.aiConfig.enableMultimodal && data.imageData && data.sensorData) {
    const multimodalResult = {
      featureType: '多模态AI融合分析',
      fusionMethod: 'attention',
      imageContribution: 0.62,
      sensorContribution: 0.38,
      combinedConfidence: extractConfig.aiConfig.inferencePrecision + Math.random() * 2,
      conclusion: '设备运行异常，可能存在过热和局部放电现象',
      recommendedAction: '建议立即停机检查'
    }
    results.push(multimodalResult)
  }
  
  return results
}

// 重置配置
function resetConfig() {
  Object.assign(extractConfig, {
    extractionMethod: 'rule_based',
    ruleConfig: {
      temperatureMin: 20,
      temperatureMax: 80,
      humidityMin: 30,
      humidityMax: 75,
      oxygenMin: 18,
      oxygenMax: 22,
      carbonDioxideMin: 300,
      carbonDioxideMax: 1000,
      carbonMonoxideMin: 0,
      carbonMonoxideMax: 10,
      temperatureChangeRate: 5,
      gasChangeRate: 10
    },
    aiConfig: {
      modelType: 'deep_learning',
      inferencePrecision: 95,
      featureImportanceThreshold: 0.3,
      enableMultimodal: true,
      confidenceThreshold: 85,
      enableExplainableAI: true
    },
    imageFeatures: ['surface_defect', 'temperature_anomaly', 'partial_discharge'],
    imageProcessTimeLimit: 100,
    sensorFeatures: ['gas_rate', 'temperature_trend'],
    sensorProcessTimeLimit: 50,
    cleaningMode: 'full_cleaning',
    integrityRequirement: 99.5
  })
  
  Object.assign(fusionConfig, {
    algorithm: 'attention',
    visionWeight: 60,
    sensorWeight: 40,
    fusionFrequency: 1,
    accuracyRequirement: 95,
    dynamicWeightAdjustment: true
  })
  
  ElMessage.success('配置已重置为默认值')
}

// 应用特征提取配置
function applyExtractConfig() {
  ElMessage.success('特征提取配置已应用')
}

// 保存特征提取配置
function saveExtractConfig() {
  ElMessage.success('特征提取配置已保存')
}

// 加载特征提取配置
function loadExtractConfig() {
  ElMessage.success('特征提取配置已加载')
}

// 应用特征融合配置
function applyFusionConfig() {
  ElMessage.success('特征融合配置已应用')
}

// 保存特征融合配置
function saveFusionConfig() {
  ElMessage.success('特征融合配置已保存')
}

// 加载特征融合配置
function loadFusionConfig() {
  ElMessage.success('特征融合配置已加载')
}

// 开始处理
function startProcessing() {
  isProcessing.value = true
  ElMessage.success('特征提取与融合处理已开始')
  
  // 根据选择的提取方式执行不同的处理逻辑
    if (extractConfig.extractionMethod === 'rule_based') {
      // 模拟规则化特征提取数据
    const mockData = {
      temperature: 65.2,
      humidity: 68.3,
      gasLevels: {
        oxygen: 20.8,
        carbonDioxide: 450,
        carbonMonoxide: 2.3
      },
      timestamp: new Date().toISOString()
    }
    const ruleResults = performRuleBasedExtraction(mockData)
    } else {
      // 模拟AI特征提取数据
    const mockData = {
      imageData: 'image_data_reference',
      sensorData: {
        temperature: [65.2, 66.1, 65.8],
        humidity: [68.3, 68.5, 68.7],
        gasLevels: {
          oxygen: [20.8, 20.7, 20.6],
          carbonDioxide: [450, 455, 460],
          carbonMonoxide: [2.3, 2.4, 2.5]
        }
      },
      timestamp: new Date().toISOString()
    }
    const aiResults = performAIBasedExtraction(mockData)
    }
  
  // 模拟处理过程中的状态更新
  setTimeout(() => {
    updateProcessingData()
  }, 1000)
}

// 停止处理
function stopProcessing() {
  isProcessing.value = false
  ElMessage.info('特征提取与融合处理已停止')
}

// 刷新性能指标
function refreshMetrics() {
  updateProcessingData()
  ElMessage.success('性能指标已刷新')
}

// 更新处理数据
function updateProcessingData() {
  // 模拟更新性能指标数据
  performanceMetrics.avgProcessTime = (Math.random() * 30 + 40).toFixed(1)
  performanceMetrics.fusionAccuracy = (Math.random() * 5 + 93).toFixed(1)
  performanceMetrics.currentFrequency = (Math.random() * 0.5 + 0.8).toFixed(1)
  performanceMetrics.cpuUsage = (Math.random() * 20 + 25).toFixed(1)
  
  // 随机更新处理状态
  performanceMetrics.processTimeStatus = Math.random() > 0.1 ? 'normal' : 'abnormal'
  performanceMetrics.accuracyStatus = Math.random() > 0.1 ? 'normal' : 'abnormal'
  performanceMetrics.frequencyStatus = Math.random() > 0.1 ? 'normal' : 'abnormal'
  performanceMetrics.cpuUsageStatus = Math.random() > 0.1 ? 'normal' : 'abnormal'
}

// 生命周期
onMounted(() => {
})
</script>

<style scoped>
.page {
  padding: 12px;
  background-color: #012136;
  color: #a3c8e0;
  min-height: 100vh;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.operation-buttons {
  display: flex;
  gap: 8px;
  margin-top: 16px;
}

.metric-card {
  background-color: #023c5a;
  padding: 16px;
  border-radius: 8px;
  text-align: center;
}

.metric-title {
  font-size: 14px;
  color: #a3c8e0;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 32px;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 4px;
}

.metric-rate {
  font-size: 14px;
  color: #a3c8e0;
}

.performance-metric {
  text-align: center;
  padding: 16px;
  background-color: #023c5a;
  border-radius: 8px;
}

.metric-label {
  font-size: 14px;
  color: #a3c8e0;
  margin-bottom: 8px;
}

.metric-status {
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 14px;
  display: inline-block;
}

.metric-status.normal {
  background-color: #67c23a;
  color: #ffffff;
}

.metric-status.abnormal {
  background-color: #f56c6c;
  color: #ffffff;
}

/* 额外的段落样式 */
p {
  color: #a3c8e0;
  margin-bottom: 12px;
  line-height: 1.6;
}

/* Element Plus 组件样式覆盖 */
:deep(.el-card) {
  background-color: #012136;
  border: 1px solid #024a70;
  color: #a3c8e0;
}

:deep(.el-card__header) {
  background-color: #012136;
  border-bottom: 1px solid #024a70;
  color: #a3c8e0;
}

:deep(.el-card__body) {
  background-color: #012136;
  color: #a3c8e0;
}

:deep(.el-form-item__label) {
  color: #a3c8e0 !important;
}

:deep(.el-radio-button__inner) {
  background-color: #012136;
  border-color: #024a70;
  color: #a3c8e0;
}

:deep(.el-radio-button__orig-radio:checked+.el-radio-button__inner) {
  background-color: #409eff;
  border-color: #409eff;
  color: #ffffff;
}

:deep(.el-table) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}

:deep(.el-table th) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
  border-bottom: 1px solid #024a70;
}

:deep(.el-table tr) {
  color: #a3c8e0 !important;
}

:deep(.el-table--striped .el-table__body tr.el-table__row--striped) {
  background-color: #023c5a !important;
}

:deep(.el-table__body tr:hover>td) {
  background-color: #024a70 !important;
}

:deep(.el-table__row) {
  background-color: #012136 !important;
}

:deep(.el-table__cell) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}

:deep(.el-slider__runway) {
  background-color: #024a70;
}

:deep(.el-slider__bar) {
  background-color: #409eff;
}

:deep(.el-slider__button) {
  border-color: #409eff;
}

:deep(.el-select) {
  --el-select-input-bg-color: #012136;
  --el-select-input-border-color: #024a70;
  --el-select-input-text-color: #a3c8e0;
}

:deep(.el-input__wrapper) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}

:deep(.el-input__inner) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}

:deep(.el-descriptions) {
  background-color: #012136 !important;
  color: #a3c8e0 !important;
}

:deep(.el-descriptions__table) {
  color: #a3c8e0 !important;
}

:deep(.el-descriptions__label) {
  color: #a3c8e0 !important;
  font-weight: 500;
  background-color: #012136 !important;
  border-color: #024a70 !important;
}

:deep(.el-descriptions__content) {
  color: #a3c8e0 !important;
  background-color: #012136 !important;
  border-color: #024a70 !important;
}

:deep(.el-tab-pane) {
  color: #a3c8e0 !important;
}

:deep(.el-tabs__content) {
  padding: 16px;
}

:deep(.el-tabs__item.is-active) {
  color: #409eff !important;
}

:deep(.el-tabs__active-bar) {
  background-color: #409eff;
}
</style>