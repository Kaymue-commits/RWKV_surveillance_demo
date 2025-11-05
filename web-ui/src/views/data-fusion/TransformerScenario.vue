<template>
  <div class="page">
    <el-row :gutter="12">
      <!-- 左侧参数配置区域 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>变压器场景配置</span>
              <el-button size="small" type="primary" text @click="resetConfig">重置</el-button>
              <el-button size="small" type="info" text @click="showConfigTemplates">配置模板</el-button>
            </div>
          </template>

          <el-form label-width="120px" :model="scenarioConfig" style="margin-bottom: 16px;">
            <el-form-item label="场景类型">
              <el-select v-model="scenarioConfig.scenarioType" style="width: 100%;" @change="onScenarioTypeChange">
                <el-option label="缺省场景检测" value="missing_detection" />
                <el-option label="异常场景识别" value="anomaly_recognition" />
                <el-option label="综合场景分析" value="comprehensive_analysis" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="图像融合质量阈值">
              <el-input-number v-model="scenarioConfig.fusionQualityThreshold" :min="80" :max="100" :step="0.5" />
              <span style="margin-left:8px">%</span>
            </el-form-item>
            
            <el-form-item label="识别置信度阈值">
              <el-input-number v-model="scenarioConfig.recognitionConfidenceThreshold" :min="85" :max="99" :step="1" />
              <span style="margin-left:8px">%</span>
            </el-form-item>
            
            <el-form-item label="故障诊断灵敏度">
              <el-slider v-model="scenarioConfig.diagnosisSensitivity" :min="1" :max="10" :step="0.5" />
              <span style="margin-left:8px">{{ scenarioConfig.diagnosisSensitivity }} (1-10)</span>
            </el-form-item>
            
            <el-form-item label="误判率上限">
              <el-slider v-model="scenarioConfig.falsePositiveLimit" :min="0.1" :max="5" :step="0.1" />
              <span style="margin-left:8px">{{ scenarioConfig.falsePositiveLimit }}%</span>
            </el-form-item>
            
            <el-form-item>
              <el-checkbox v-model="scenarioConfig.enableEarlyWarning">启用早期预警</el-checkbox>
            </el-form-item>
            
            <el-form-item>
              <el-checkbox v-model="scenarioConfig.enableDynamicAdjustment">启用动态参数调整</el-checkbox>
            </el-form-item>
            
            <el-form-item label="处理模式" v-if="scenarioConfig.scenarioType !== 'missing_detection'">
              <el-radio-group v-model="scenarioConfig.processingMode">
                <el-radio-button label="实时处理" />
                <el-radio-button label="批量处理" />
              </el-radio-group>
            </el-form-item>
          </el-form>

          <div class="operation-buttons">
            <el-button type="primary" @click="applyScenarioConfig">应用配置</el-button>
            <el-button @click="saveScenarioConfig">保存配置</el-button>
            <el-button @click="loadScenarioConfig">加载配置</el-button>
          </div>
        </el-card>

        <el-card style="margin-top:12px" shadow="hover">
          <template #header>
            <div class="card-header">
              <span>计算方法配置</span>
              <el-button size="small" text @click="showMethodSettings">方法设置</el-button>
            </div>
          </template>

          <el-table :data="calculationMethods" size="small" border>
            <el-table-column prop="metric" label="指标名称" width="180" />
            <el-table-column prop="method" label="计算方法" width="280">
              <template #default="scope">
                <el-tooltip :content="scope.row.description" placement="top">
                  <span>{{ scope.row.method }}</span>
                </el-tooltip>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="80">
              <template #default="scope">
                <el-tag :type="scope.row.status === 'active' ? 'success' : 'info'" size="small">
                  {{ scope.row.status === 'active' ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 右侧数据展示区域 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>变压器场景处理监控</span>
              <div>
                <el-tag v-if="isProcessing" type="warning" effect="dark">处理中</el-tag>
                <el-button size="small" type="primary" @click="startProcessing" :disabled="isProcessing">开始处理</el-button>
                <el-button size="small" @click="stopProcessing" :disabled="!isProcessing">停止处理</el-button>
                <el-button size="small" type="info" @click="showExportOptions">导出报告</el-button>
                <el-button size="small" type="warning" @click="showHistoryData">历史数据</el-button>
              </div>
            </div>
          </template>
          
          <div class="update-time" v-if="updateTime">
            <span>更新时间: {{ updateTime }}</span>
          </div>
          
          <el-tabs v-model="activeTab" type="border-card">
            <!-- 图像融合质量评估 -->
            <el-tab-pane label="图像融合质量评估">
              <el-row :gutter="16" style="margin-bottom:16px;">
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">空间细节保留度</div>
                    <div class="metric-value">{{ imageFusionMetrics.spatialDetail.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≥90%</div>
                    <div class="metric-trend" :class="getTrendClass(imageFusionMetrics.spatialDetailTrend)">
                      {{ getTrendText(imageFusionMetrics.spatialDetailTrend) }}
                    </div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">光谱信息保真度</div>
                    <div class="metric-value">{{ imageFusionMetrics.spectralFidelity.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≥95%</div>
                    <div class="metric-trend" :class="getTrendClass(imageFusionMetrics.spectralFidelityTrend)">
                      {{ getTrendText(imageFusionMetrics.spectralFidelityTrend) }}
                    </div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">视觉效果评分</div>
                    <div class="metric-value">{{ imageFusionMetrics.visualQuality.toFixed(1) }}/10</div>
                    <div class="metric-target">目标: ≥9.0</div>
                    <div class="metric-trend" :class="getTrendClass(imageFusionMetrics.visualQualityTrend)">
                      {{ getTrendText(imageFusionMetrics.visualQualityTrend) }}
                    </div>
                  </div>
                </el-col>
              </el-row>
              
              <el-table :data="fusionQualityDetails" height="300" size="small" border>
                <el-table-column prop="imageId" label="图像ID" width="100" />
                <el-table-column prop="imageType" label="图像类型" width="120" />
                <el-table-column prop="spatialDetail" label="空间细节" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.spatialDetail" :format="() => `${scope.row.spatialDetail.toFixed(1)}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="spectralFidelity" label="光谱保真" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.spectralFidelity" :format="() => `${scope.row.spectralFidelity.toFixed(1)}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="visualQuality" label="视觉质量" width="100" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === '合格' ? 'success' : 'warning'" :effect="'dark'">
                      {{ scope.row.status }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="100">
                  <template #default="scope">
                    <el-button size="small" type="primary" text @click="showImageDetails(scope.row)">
                      查看详情
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>

            <!-- 目标识别准确率 -->
            <el-tab-pane label="目标识别准确率">
              <el-row :gutter="16" style="margin-bottom:16px;">
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">主体检测率</div>
                    <div class="metric-value">{{ recognitionMetrics.mainDetectionRate.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≥98%</div>
                    <div class="metric-trend" :class="getTrendClass(recognitionMetrics.mainDetectionTrend)">
                      {{ getTrendText(recognitionMetrics.mainDetectionTrend) }}
                    </div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">部件识别准确率</div>
                    <div class="metric-value">{{ recognitionMetrics.componentAccuracy.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≥95%</div>
                    <div class="metric-trend" :class="getTrendClass(recognitionMetrics.componentAccuracyTrend)">
                      {{ getTrendText(recognitionMetrics.componentAccuracyTrend) }}
                    </div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">平均定位误差</div>
                    <div class="metric-value">{{ recognitionMetrics.positioningError.toFixed(1) }} mm</div>
                    <div class="metric-target">目标: ≤5mm</div>
                    <div class="metric-trend" :class="getTrendClass(recognitionMetrics.positioningErrorTrend)">
                      {{ getTrendText(recognitionMetrics.positioningErrorTrend) }}
                    </div>
                  </div>
                </el-col>
              </el-row>
              
              <div class="filter-bar">
                <el-select v-model="recognitionFilter" placeholder="筛选部件类型" style="width: 180px; margin-right: 10px;">
                  <el-option label="全部" value="" />
                  <el-option label="绕组" value="winding" />
                  <el-option label="铁芯" value="core" />
                  <el-option label="冷却系统" value="cooling" />
                  <el-option label="绝缘部件" value="insulation" />
                </el-select>
                <el-button type="primary" size="small" @click="refreshRecognitionData">刷新数据</el-button>
              </div>
              
              <el-table :data="filteredRecognitionDetails" height="300" size="small" border>
                <el-table-column prop="componentType" label="部件类型" width="120" />
                <el-table-column prop="detectionRate" label="检测率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.detectionRate" :format="() => `${scope.row.detectionRate.toFixed(1)}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="accuracy" label="准确率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.accuracy" :format="() => `${scope.row.accuracy.toFixed(1)}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="positioningError" label="定位误差(mm)" width="120" />
                <el-table-column prop="sampleCount" label="样本数" width="80" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === '合格' ? 'success' : 'warning'" :effect="'dark'">
                      {{ scope.row.status }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="100">
                  <template #default="scope">
                    <el-button size="small" type="primary" text @click="showRecognitionDetails(scope.row)">
                      分析报告
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>
            
            <!-- 故障诊断精度及效率 -->
            <el-tab-pane label="故障诊断精度及效率">
              <el-row :gutter="16" style="margin-bottom:16px;">
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">故障识别准确率</div>
                    <div class="metric-value">{{ diagnosisMetrics.faultRecognitionAccuracy.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≥92%</div>
                    <div class="metric-trend" :class="getTrendClass(diagnosisMetrics.accuracyTrend)">
                      {{ getTrendText(diagnosisMetrics.accuracyTrend) }}
                    </div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">早期预警灵敏度</div>
                    <div class="metric-value">{{ diagnosisMetrics.earlyWarningSensitivity.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≥85%</div>
                    <div class="metric-trend" :class="getTrendClass(diagnosisMetrics.sensitivityTrend)">
                      {{ getTrendText(diagnosisMetrics.sensitivityTrend) }}
                    </div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">误报率</div>
                    <div class="metric-value">{{ diagnosisMetrics.falsePositiveRate.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≤3%</div>
                    <div class="metric-trend" :class="getTrendClass(diagnosisMetrics.falsePositiveTrend)">
                      {{ getTrendText(diagnosisMetrics.falsePositiveTrend) }}
                    </div>
                  </div>
                </el-col>
              </el-row>
              
              <el-table :data="diagnosisDetails" height="300" size="small" border>
                <el-table-column prop="faultType" label="故障类型" width="120" />
                <el-table-column prop="recognitionRate" label="识别率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.recognitionRate" :format="() => `${scope.row.recognitionRate.toFixed(1)}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="earlyWarningRate" label="预警率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.earlyWarningRate" :format="() => `${scope.row.earlyWarningRate.toFixed(1)}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="processingTime" label="处理时间(ms)" width="120" />
                <el-table-column prop="priority" label="优先级" width="80">
                  <template #default="scope">
                    <el-tag :type="getPriorityType(scope.row.priority)" size="small">
                      {{ scope.row.priority }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === '正常' ? 'success' : 'danger'" :effect="'dark'">
                      {{ scope.row.status }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="100">
                  <template #default="scope">
                    <el-button size="small" type="primary" text @click="showDiagnosisDetails(scope.row)">
                      诊断报告
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>
            
            <!-- 历史数据分析 -->
            <el-tab-pane label="历史数据分析">
              <div class="history-filter">
                <el-date-picker v-model="historyDateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" style="width: 300px;" />
                <el-select v-model="historyMetricType" placeholder="选择指标类型" style="width: 180px; margin-left: 10px;">
                  <el-option label="融合质量" value="fusion" />
                  <el-option label="识别准确率" value="recognition" />
                  <el-option label="诊断效率" value="diagnosis" />
                </el-select>
                <el-button type="primary" size="small" @click="queryHistoryData">查询</el-button>
                <el-button type="success" size="small" @click="showTrendChart">趋势图表</el-button>
              </div>
              
              <el-table :data="historyData" height="350" size="small" border>
                <el-table-column prop="date" label="日期" width="150" />
                <el-table-column prop="metricName" label="指标名称" width="150" />
                <el-table-column prop="metricValue" label="指标值" width="120" />
                <el-table-column prop="targetValue" label="目标值" width="120" />
                <el-table-column prop="variance" label="变化率" width="100">
                  <template #default="scope">
                    <span :class="scope.row.variance > 0 ? 'text-green' : 'text-red'">
                      {{ scope.row.variance > 0 ? '+' : '' }}{{ scope.row.variance.toFixed(2) }}%
                    </span>
                  </template>
                </el-table-column>
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === '合格' ? 'success' : 'warning'" :effect="'dark'">
                      {{ scope.row.status }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="100">
                  <template #default="scope">
                    <el-button size="small" type="primary" text @click="showHistoryDetail(scope.row)">
                      详情
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-tab-pane>

            <!-- 故障诊断精度及效率 -->
            <el-tab-pane label="故障诊断精度及效率">
              <el-row :gutter="16" style="margin-bottom:16px;">
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">故障识别准确率</div>
                    <div class="metric-value">{{ diagnosisMetrics.faultRecognitionAccuracy.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≥96%</div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">早期预警灵敏度</div>
                    <div class="metric-value">{{ diagnosisMetrics.earlyWarningSensitivity.toFixed(2) }}</div>
                    <div class="metric-target">目标: ≥8.5</div>
                  </div>
                </el-col>
                <el-col :span="8">
                  <div class="metric-card">
                    <div class="metric-title">误判率</div>
                    <div class="metric-value">{{ diagnosisMetrics.falsePositiveRate.toFixed(2) }}%</div>
                    <div class="metric-target">目标: ≤1.5%</div>
                  </div>
                </el-col>
              </el-row>
              
              <el-table :data="diagnosisDetails" height="300" size="small" border>
                <el-table-column prop="faultType" label="故障类型" width="120" />
                <el-table-column prop="recognitionRate" label="识别率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.recognitionRate" :format="() => `${scope.row.recognitionRate.toFixed(1)}%`" size="small" />
                  </template>
                </el-table-column>
                <el-table-column prop="falsePositiveRate" label="误判率" width="120">
                  <template #default="scope">
                    <el-progress :percentage="scope.row.falsePositiveRate" :format="() => `${scope.row.falsePositiveRate.toFixed(2)}%`" size="small" color="#f56c6c" />
                  </template>
                </el-table-column>
                <el-table-column prop="diagnosisTime" label="诊断时间(ms)" width="120" />
                <el-table-column prop="warningTime" label="预警提前量(s)" width="120" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === '合格' ? 'success' : 'warning'" :effect="'dark'">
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
                <span>场景处理性能指标</span>
                <el-button size="small" type="info" text @click="showPerformanceReport">性能报告</el-button>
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
                  <div class="metric-trend" :class="getTrendClass(performanceMetrics.processTimeTrend)">
                    {{ getTrendText(performanceMetrics.processTimeTrend) }}
                  </div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="performance-metric">
                  <div class="metric-label">场景分析准确率</div>
                  <div class="metric-value">{{ performanceMetrics.analysisAccuracy }}%</div>
                  <div class="metric-status" :class="performanceMetrics.accuracyStatus">
                    {{ performanceMetrics.accuracyStatus === 'normal' ? '正常' : '异常' }}
                  </div>
                  <div class="metric-trend" :class="getTrendClass(performanceMetrics.accuracyTrend)">
                    {{ getTrendText(performanceMetrics.accuracyTrend) }}
                  </div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="performance-metric">
                  <div class="metric-label">缺省检测率</div>
                  <div class="metric-value">{{ performanceMetrics.missingDetectionRate }}%</div>
                  <div class="metric-status" :class="performanceMetrics.detectionStatus">
                    {{ performanceMetrics.detectionStatus === 'normal' ? '正常' : '异常' }}
                  </div>
                  <div class="metric-trend" :class="getTrendClass(performanceMetrics.detectionTrend)">
                    {{ getTrendText(performanceMetrics.detectionTrend) }}
                  </div>
                </div>
              </el-col>
              <el-col :span="6">
                <div class="performance-metric">
                  <div class="metric-label">资源利用率</div>
                  <div class="metric-value">{{ performanceMetrics.resourceUtilization }}%</div>
                  <div class="metric-status" :class="performanceMetrics.utilizationStatus">
                    {{ performanceMetrics.utilizationStatus === 'normal' ? '正常' : '异常' }}
                  </div>
                  <div class="metric-trend" :class="getTrendClass(performanceMetrics.utilizationTrend)">
                    {{ getTrendText(performanceMetrics.utilizationTrend) }}
                  </div>
                </div>
              </el-col>
            </el-row>
          </el-card>
        </el-col>
      </el-row>
      
      <!-- 配置模板对话框 -->
      <el-dialog v-model="showConfigTemplatesDialog" title="配置模板" width="600px">
        <el-table :data="configTemplates" style="width: 100%">
          <el-table-column prop="name" label="模板名称" width="180" />
          <el-table-column prop="description" label="模板描述" />
          <el-table-column label="操作" width="120" fixed="right">
            <template #default="scope">
              <el-button size="small" type="primary" @click="applyTemplate(scope.row)">应用</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-dialog>
      
      <!-- 导出选项对话框 -->
      <el-dialog v-model="showExportDialog" title="导出报告" width="500px">
        <el-form label-width="100px">
          <el-form-item label="导出类型">
            <el-radio-group v-model="exportType">
              <el-radio-button label="PDF" />
              <el-radio-button label="Excel" />
              <el-radio-button label="CSV" />
            </el-radio-group>
          </el-form-item>
          <el-form-item label="报告内容">
            <el-checkbox-group v-model="exportContents">
              <el-checkbox label="融合质量数据" />
              <el-checkbox label="识别准确率数据" />
              <el-checkbox label="诊断精度数据" />
              <el-checkbox label="性能指标数据" />
              <el-checkbox label="历史趋势数据" />
            </el-checkbox-group>
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showExportDialog = false">取消</el-button>
          <el-button type="primary" @click="exportReport">导出</el-button>
        </template>
      </el-dialog>
      
      <!-- 详情对话框 -->
      <el-dialog v-model="showImageDetailsDialog" title="图像详情" width="800px">
        <div v-if="selectedImage" class="details-content">
          <el-image :src="selectedImage.previewUrl || ''" fit="contain" style="width: 100%; height: 400px;" />
          <el-descriptions :column="2" border style="margin-top: 20px;">
            <el-descriptions-item label="图像ID">{{ selectedImage.imageId }}</el-descriptions-item>
            <el-descriptions-item label="图像类型">{{ selectedImage.imageType }}</el-descriptions-item>
            <el-descriptions-item label="空间细节" span="2">
              <el-progress :percentage="selectedImage.spatialDetail" status="success" />
            </el-descriptions-item>
            <el-descriptions-item label="光谱保真" span="2">
              <el-progress :percentage="selectedImage.spectralFidelity" status="success" />
            </el-descriptions-item>
            <el-descriptions-item label="视觉质量">{{ selectedImage.visualQuality }}</el-descriptions-item>
            <el-descriptions-item label="状态">{{ selectedImage.status }}</el-descriptions-item>
          </el-descriptions>
        </div>
      </el-dialog>
      
      <!-- 识别详情对话框 -->
      <el-dialog v-model="showRecognitionDetailsDialog" title="识别分析报告" width="700px">
        <div v-if="selectedRecognition" class="details-content">
          <div class="detail-section">
            <h4>{{ selectedRecognition.componentType }} 识别分析</h4>
            <el-descriptions :column="3" border>
              <el-descriptions-item label="检测率">{{ selectedRecognition.detectionRate.toFixed(2) }}%</el-descriptions-item>
              <el-descriptions-item label="准确率">{{ selectedRecognition.accuracy.toFixed(2) }}%</el-descriptions-item>
              <el-descriptions-item label="定位误差">{{ selectedRecognition.positioningError.toFixed(2) }}mm</el-descriptions-item>
              <el-descriptions-item label="样本数">{{ selectedRecognition.sampleCount }}</el-descriptions-item>
              <el-descriptions-item label="状态">{{ selectedRecognition.status }}</el-descriptions-item>
              <el-descriptions-item label="置信度评分">{{ selectedRecognition.confidenceScore || '-' }}</el-descriptions-item>
            </el-descriptions>
          </div>
          <div class="detail-section">
            <h4>历史趋势</h4>
            <div class="trend-chart" style="height: 200px; background-color: #f5f7fa; border-radius: 4px; display: flex; align-items: center; justify-content: center;">
              <!-- 这里可以放置图表组件 -->
              <span>趋势图表区域</span>
            </div>
          </div>
        </div>
      </el-dialog>
      
      <!-- 诊断详情对话框 -->
      <el-dialog v-model="showDiagnosisDetailsDialog" title="故障诊断报告" width="700px">
        <div v-if="selectedDiagnosis" class="details-content">
          <div class="detail-section">
            <h4>{{ selectedDiagnosis.faultType }} 诊断详情</h4>
            <el-descriptions :column="3" border>
              <el-descriptions-item label="识别率">{{ selectedDiagnosis.recognitionRate.toFixed(2) }}%</el-descriptions-item>
              <el-descriptions-item label="预警率">{{ (selectedDiagnosis.earlyWarningRate || 0).toFixed(2) }}%</el-descriptions-item>
              <el-descriptions-item label="处理时间">{{ selectedDiagnosis.processingTime || '-' }}ms</el-descriptions-item>
              <el-descriptions-item label="优先级">{{ selectedDiagnosis.priority || '-' }}</el-descriptions-item>
              <el-descriptions-item label="状态">{{ selectedDiagnosis.status }}</el-descriptions-item>
              <el-descriptions-item label="严重程度">{{ selectedDiagnosis.severity || '-' }}</el-descriptions-item>
            </el-descriptions>
          </div>
          <div class="detail-section">
            <h4>诊断建议</h4>
            <el-alert :title="selectedDiagnosis.advice || '暂无建议'" type="info" show-icon :description="selectedDiagnosis.description || '暂无详细描述'" />
          </div>
        </div>
      </el-dialog>
      
      <!-- 历史详情对话框 -->
      <el-dialog v-model="showHistoryDetailDialog" title="历史数据详情" width="600px">
        <div v-if="selectedHistoryItem" class="details-content">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="日期">{{ selectedHistoryItem.date }}</el-descriptions-item>
            <el-descriptions-item label="指标名称">{{ selectedHistoryItem.metricName }}</el-descriptions-item>
            <el-descriptions-item label="指标值">{{ selectedHistoryItem.metricValue }}</el-descriptions-item>
            <el-descriptions-item label="目标值">{{ selectedHistoryItem.targetValue }}</el-descriptions-item>
            <el-descriptions-item label="变化率" :span="2">
              <span :class="selectedHistoryItem.variance > 0 ? 'text-green' : 'text-red'">
                {{ selectedHistoryItem.variance > 0 ? '+' : '' }}{{ selectedHistoryItem.variance.toFixed(2) }}%
              </span>
            </el-descriptions-item>
            <el-descriptions-item label="状态">{{ selectedHistoryItem.status }}</el-descriptions-item>
            <el-descriptions-item label="记录ID">{{ selectedHistoryItem.recordId || '-' }}</el-descriptions-item>
          </el-descriptions>
        </div>
      </el-dialog>
      
      <!-- 趋势图表对话框 -->
      <el-dialog v-model="showTrendChartDialog" title="指标趋势分析" width="900px">
        <div class="trend-chart-container" style="height: 400px; background-color: #f5f7fa; border-radius: 4px; display: flex; align-items: center; justify-content: center;">
          <!-- 这里可以放置图表组件 -->
          <span>趋势图表展示区域</span>
        </div>
      </el-dialog>
    </div>
  </template>

<script setup lang="ts">
  // 场景配置
  const scenarioConfig = ref({
    scenarioType: 'missing_detection',
    fusionQualityThreshold: 95,
    recognitionConfidenceThreshold: 90,
    diagnosisSensitivity: 7.5,
    falsePositiveLimit: 2.0,
    enableEarlyWarning: true,
    enableDynamicAdjustment: false,
    processingMode: '实时处理'
  });
  
  // 计算方法配置
  const calculationMethods = ref([
    { metric: '空间细节保留度', method: '小波变换法', description: '使用小波变换进行多尺度分析', status: 'active' },
    { metric: '光谱信息保真度', method: '主成分分析法', description: '保留原始光谱特征', status: 'active' },
    { metric: '视觉效果评分', method: '结构相似度法', description: '基于SSIM算法评估', status: 'active' },
    { metric: '目标检测率', method: '深度学习法', description: '基于YOLO模型检测', status: 'active' },
    { metric: '故障识别率', method: '特征匹配法', description: '基于模板特征匹配', status: 'active' }
  ]);
  
  // 响应式数据
  const activeTab = ref('0');
  const isProcessing = ref(false);
  const updateTime = ref('');
  const recognitionFilter = ref('');
  const historyDateRange = ref([]);
  const historyMetricType = ref('');
  
  // 对话框控制
  const showConfigTemplatesDialog = ref(false);
  const showExportDialog = ref(false);
  const showImageDetailsDialog = ref(false);
  const showRecognitionDetailsDialog = ref(false);
  const showDiagnosisDetailsDialog = ref(false);
  const showHistoryDetailDialog = ref(false);
  const showTrendChartDialog = ref(false);
  
  // 导出配置
  const exportType = ref('PDF');
  const exportContents = ref(['融合质量数据', '识别准确率数据', '诊断精度数据']);
  
  // 选中项
  const selectedImage = ref(null);
  const selectedRecognition = ref(null);
  const selectedDiagnosis = ref(null);
  const selectedHistoryItem = ref(null);
  
  // 配置模板数据
  const configTemplates = ref([
    { name: '标准场景配置', description: '适用于常规变压器场景检测' },
    { name: '高精度模式', description: '提高识别准确率，适用于关键设备检测' },
    { name: '快速分析模式', description: '优先保证处理速度，适用于批量检测' },
    { name: '早期预警模式', description: '提高预警灵敏度，适用于预防性维护' }
  ]);
  
  // 图像融合质量指标
  const imageFusionMetrics = ref({
    spatialDetail: 93.5,
    spectralFidelity: 96.8,
    visualQuality: 9.2,
    spatialDetailTrend: 'up',
    spectralFidelityTrend: 'stable',
    visualQualityTrend: 'up'
  });
  
  // 识别指标
  const recognitionMetrics = ref({
    mainDetectionRate: 98.2,
    componentAccuracy: 95.7,
    positioningError: 3.2,
    mainDetectionTrend: 'up',
    componentAccuracyTrend: 'up',
    positioningErrorTrend: 'down'
  });
  
  // 诊断指标
  const diagnosisMetrics = ref({
    faultRecognitionAccuracy: 92.8,
    earlyWarningSensitivity: 87.5,
    falsePositiveRate: 2.3,
    accuracyTrend: 'up',
    sensitivityTrend: 'up',
    falsePositiveTrend: 'down'
  });
  
  // 性能指标
  const performanceMetrics = ref({
    avgProcessTime: 25.3,
    analysisAccuracy: 96.2,
    missingDetectionRate: 99.1,
    resourceUtilization: 65.8,
    processTimeStatus: 'normal',
    accuracyStatus: 'normal',
    detectionStatus: 'normal',
    utilizationStatus: 'normal',
    processTimeTrend: 'down',
    accuracyTrend: 'up',
    detectionTrend: 'stable',
    utilizationTrend: 'up'
  });
  
  // 表格数据
  const fusionQualityDetails = ref([
    { imageId: 'IMG001', imageType: '红外图像', spatialDetail: 92.5, spectralFidelity: 96.8, visualQuality: 9.0, status: '合格', previewUrl: '' },
    { imageId: 'IMG002', imageType: '可见光图像', spatialDetail: 94.2, spectralFidelity: 97.1, visualQuality: 9.3, status: '合格', previewUrl: '' },
    { imageId: 'IMG003', imageType: '超声图像', spatialDetail: 91.8, spectralFidelity: 95.9, visualQuality: 8.9, status: '合格', previewUrl: '' },
    { imageId: 'IMG004', imageType: '红外图像', spatialDetail: 93.1, spectralFidelity: 96.5, visualQuality: 9.1, status: '合格', previewUrl: '' }
  ]);
  
  const recognitionDetails = ref([
    { componentType: '绕组', detectionRate: 98.5, accuracy: 96.2, positioningError: 2.8, sampleCount: 256, status: '合格', confidenceScore: 97.3 },
    { componentType: '铁芯', detectionRate: 97.8, accuracy: 95.5, positioningError: 3.1, sampleCount: 189, status: '合格', confidenceScore: 96.8 },
    { componentType: '冷却系统', detectionRate: 98.2, accuracy: 94.9, positioningError: 3.5, sampleCount: 145, status: '合格', confidenceScore: 96.1 },
    { componentType: '绝缘部件', detectionRate: 97.5, accuracy: 94.2, positioningError: 3.8, sampleCount: 213, status: '合格', confidenceScore: 95.7 }
  ]);
  
  const diagnosisDetails = ref([
    { faultType: '过热故障', recognitionRate: 93.2, earlyWarningRate: 88.5, processingTime: 120, priority: '高', status: '正常', severity: '中等', advice: '建议定期检查冷却系统', description: '该故障类型通常由散热不良引起' },
    { faultType: '绝缘老化', recognitionRate: 91.8, earlyWarningRate: 86.2, processingTime: 150, priority: '中', status: '正常', severity: '低', advice: '建议进行绝缘电阻测试', description: '长期运行导致的自然老化现象' },
    { faultType: '局部放电', recognitionRate: 94.5, earlyWarningRate: 89.3, processingTime: 135, priority: '高', status: '正常', severity: '高', advice: '建议立即检修', description: '可能导致严重绝缘损坏的故障类型' },
    { faultType: '机械异常', recognitionRate: 90.5, earlyWarningRate: 84.7, processingTime: 165, priority: '中', status: '正常', severity: '低', advice: '建议检查机械部件', description: '可能由振动或安装问题引起' }
  ]);
  
  const historyData = ref([
    { date: '2024-01-15', metricName: '空间细节保留度', metricValue: '93.5%', targetValue: '≥90%', variance: 1.2, status: '合格', recordId: 'HIS001' },
    { date: '2024-01-15', metricName: '部件识别准确率', metricValue: '95.7%', targetValue: '≥95%', variance: 0.8, status: '合格', recordId: 'HIS002' },
    { date: '2024-01-15', metricName: '故障识别准确率', metricValue: '92.8%', targetValue: '≥92%', variance: 0.5, status: '合格', recordId: 'HIS003' },
    { date: '2024-01-14', metricName: '空间细节保留度', metricValue: '92.3%', targetValue: '≥90%', variance: 0.3, status: '合格', recordId: 'HIS004' },
    { date: '2024-01-14', metricName: '部件识别准确率', metricValue: '94.9%', targetValue: '≥95%', variance: -0.2, status: '合格', recordId: 'HIS005' },
    { date: '2024-01-14', metricName: '故障识别准确率', metricValue: '92.3%', targetValue: '≥92%', variance: 0.2, status: '合格', recordId: 'HIS006' }
  ]);
  
  // 计算属性
  const filteredRecognitionDetails = computed(() => {
    if (!recognitionFilter.value) return recognitionDetails.value;
    return recognitionDetails.value.filter(item => item.componentType.toLowerCase().includes(recognitionFilter.value.toLowerCase()));
  });
  
  // 方法定义
  const resetConfig = () => {
    scenarioConfig.value = {
      scenarioType: 'missing_detection',
      fusionQualityThreshold: 95,
      recognitionConfidenceThreshold: 90,
      diagnosisSensitivity: 7.5,
      falsePositiveLimit: 2.0,
      enableEarlyWarning: true,
      enableDynamicAdjustment: false,
      processingMode: '实时处理'
    };
    ElMessage.success('配置已重置');
  };
  
  const applyScenarioConfig = () => {
    ElMessage.success('配置已应用');
    updateTime.value = new Date().toLocaleString('zh-CN');
  };
  
  const saveScenarioConfig = () => {
    ElMessage.success('配置已保存');
  };
  
  const loadScenarioConfig = () => {
    ElMessage.success('配置已加载');
  };
  
  const startProcessing = () => {
    isProcessing.value = true;
    ElMessage.info('开始处理场景数据');
    // 模拟处理
    setTimeout(() => {
      updateProcessingData();
    }, 2000);
  };
  
  const stopProcessing = () => {
    isProcessing.value = false;
    ElMessage.info('已停止处理');
  };
  
  const updateProcessingData = () => {
    // 模拟数据更新
    updateTime.value = new Date().toLocaleString('zh-CN');
    if (isProcessing.value) {
      setTimeout(updateProcessingData, 5000);
    }
  };
  
  const refreshMetrics = () => {
    ElMessage.success('指标数据已刷新');
    updateTime.value = new Date().toLocaleString('zh-CN');
  };
  
  // 新功能方法
  const onScenarioTypeChange = () => {
    // 场景类型改变时的处理
    if (scenarioConfig.value.scenarioType === 'missing_detection') {
      scenarioConfig.value.processingMode = '';
    }
  };
  
  const showConfigTemplates = () => {
    showConfigTemplatesDialog.value = true;
  };
  
  const applyTemplate = (template) => {
    ElMessage.success(`已应用模板: ${template.name}`);
    showConfigTemplatesDialog.value = false;
  };
  
  const showMethodSettings = () => {
    ElMessage.info('计算方法设置功能待实现');
  };
  
  const showExportOptions = () => {
    showExportDialog.value = true;
  };
  
  const exportReport = () => {
    ElMessage.success(`报告已导出为${exportType.value}格式`);
    showExportDialog.value = false;
  };
  
  const showHistoryData = () => {
    activeTab.value = '3'; // 切换到历史数据分析标签页
  };
  
  const queryHistoryData = () => {
    ElMessage.success('历史数据查询成功');
  };
  
  const showTrendChart = () => {
    showTrendChartDialog.value = true;
  };
  
  const showImageDetails = (image) => {
    selectedImage.value = { ...image };
    showImageDetailsDialog.value = true;
  };
  
  const showRecognitionDetails = (recognition) => {
    selectedRecognition.value = { ...recognition };
    showRecognitionDetailsDialog.value = true;
  };
  
  const showDiagnosisDetails = (diagnosis) => {
    selectedDiagnosis.value = { ...diagnosis };
    showDiagnosisDetailsDialog.value = true;
  };
  
  const showHistoryDetail = (historyItem) => {
    selectedHistoryItem.value = { ...historyItem };
    showHistoryDetailDialog.value = true;
  };
  
  const showPerformanceReport = () => {
    ElMessage.info('性能报告功能待实现');
  };
  
  const refreshRecognitionData = () => {
    ElMessage.success('识别数据已刷新');
  };
  
  // 辅助方法
  const getTrendClass = (trend) => {
    switch (trend) {
      case 'up': return 'trend-up';
      case 'down': return 'trend-down';
      case 'stable': return 'trend-stable';
      default: return '';
    }
  };
  
  const getTrendText = (trend) => {
    switch (trend) {
      case 'up': return '↑ 上升';
      case 'down': return '↓ 下降';
      case 'stable': return '→ 稳定';
      default: return '';
    }
  };
  
  const getPriorityType = (priority) => {
    switch (priority) {
      case '高': return 'danger';
      case '中': return 'warning';
      case '低': return 'info';
      default: return 'info';
    }
  };
  
  // 生命周期
  onMounted(() => {
    // 初始化数据
    updateTime.value = new Date().toLocaleString('zh-CN');
  });

// 计算方法配置（已在上方声明）
// 变量calculationMethods已在script setup的开头部分定义

// 图像融合质量指标（已在上方声明）

// 融合质量详情（已在上方声明）
// 识别指标（已在上方声明）

// 识别详情（已在上方声明）
// 诊断指标（已在上方声明）
// 诊断详情（已在上方声明）

// 性能指标（已在上方声明）
// 重置配置（已在上方声明）
// 函数resetConfig已在script setup的开头部分定义

// 应用场景配置（已在上方声明）

// 保存场景配置（已在上方声明）
  // 加载场景配置（已在上方声明）
  // 开始处理（已在上方声明）

// 停止处理（已在上方声明）

// 刷新性能指标（已在上方声明）

// 更新处理数据（已在上方声明）

// 生命周期
onMounted(() => {
  updateTime.value = new Date().toLocaleString('zh-CN')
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

.metric-target {
  font-size: 12px;
  color: #67c23a;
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