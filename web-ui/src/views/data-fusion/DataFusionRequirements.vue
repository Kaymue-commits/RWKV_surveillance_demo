<template>
  <div class="data-fusion-requirements">
    <el-card class="custom-card">
      <template #header>
        <div class="card-header">
          <span class="card-title">1.4 数据融合技术要求</span>
          <span class="card-description">数据融合模块的技术规范与性能指标要求</span>
        </div>
      </template>
      
      <el-row :gutter="20">
        <!-- 左侧参数配置区域 -->
        <el-col :span="12">
          <el-card class="sub-card">
            <template #header>
              <div class="sub-card-header">
                <span>技术要求配置</span>
              </div>
            </template>
            
            <el-form
              ref="requirementsFormRef"
              :model="requirementsConfig"
              label-width="120px"
              class="requirements-form"
            >
              <el-form-item label="数据融合精度要求">
                <el-select v-model="requirementsConfig.precisionLevel" class="w-60">
                  <el-option label="高精度" value="high" />
                  <el-option label="中精度" value="medium" />
                  <el-option label="低精度" value="low" />
                </el-select>
              </el-form-item>
              
              <el-form-item label="实时处理延迟要求">
                <el-input-number 
                  v-model="requirementsConfig.maxLatency" 
                  :min="10" 
                  :max="1000" 
                  :step="10" 
                  class="w-60"
                />
                <span class="suffix-text">毫秒</span>
              </el-form-item>
              
              <el-form-item label="数据同步精度要求">
                <el-slider 
                  v-model="requirementsConfig.syncPrecision" 
                  :min="1" 
                  :max="100" 
                  :step="1"
                  show-input
                />
                <span class="suffix-text">%</span>
              </el-form-item>
              
              <el-form-item label="数据处理稳定性">
                <el-rate v-model="requirementsConfig.stabilityRating" :max="5" />
              </el-form-item>
              
              <el-form-item label="支持的数据类型">
                <el-checkbox-group v-model="requirementsConfig.supportedDataTypes">
                  <el-checkbox label="视频流">视频流</el-checkbox>
                  <el-checkbox label="图像">图像</el-checkbox>
                  <el-checkbox label="传感器数据">传感器数据</el-checkbox>
                  <el-checkbox label="文本数据">文本数据</el-checkbox>
                </el-checkbox-group>
              </el-form-item>
              
              <el-form-item>
                <el-button type="primary" @click="saveRequirements" class="mr-2">保存要求配置</el-button>
                <el-button @click="resetRequirements">重置</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>
        
        <!-- 右侧数据展示区域 -->
        <el-col :span="12">
          <!-- 性能指标卡片 -->
          <el-card class="sub-card mb-4">
            <template #header>
              <div class="sub-card-header">
                <span>性能指标要求</span>
              </div>
            </template>
            
            <div class="metrics-container">
              <div class="metric-item">
                <div class="metric-label">数据处理吞吐量</div>
                <div class="metric-value">≥ 100 Mbps</div>
                <div class="metric-desc">系统应支持的最小数据处理速率</div>
              </div>
              
              <div class="metric-item">
                <div class="metric-label">融合算法准确率</div>
                <div class="metric-value">≥ 95%</div>
                <el-progress 
                  :percentage="95" 
                  :format="() => '95%'" 
                  :color="progressColor"
                  class="mt-2"
                />
              </div>
              
              <div class="metric-item">
                <div class="metric-label">硬件资源占用</div>
                <div class="metric-value">CPU: ≤ 30% | 内存: ≤ 2GB</div>
              </div>
              
              <div class="metric-item">
                <div class="metric-label">系统稳定性</div>
                <div class="metric-value">≥ 99.9%</div>
                <el-progress 
                  :percentage="99.9" 
                  :format="() => '99.9%'" 
                  :color="progressColor"
                  class="mt-2"
                />
              </div>
            </div>
          </el-card>
          
          <!-- 技术规范表格 -->
          <el-card class="sub-card">
            <template #header>
              <div class="sub-card-header">
                <span>技术规范详情</span>
              </div>
            </template>
            
            <el-table :data="technicalSpecs" style="width: 100%">
              <el-table-column prop="specName" label="规范名称" width="180" />
              <el-table-column prop="description" label="描述" />
              <el-table-column prop="requirement" label="要求" width="150" />
              <el-table-column prop="status" label="状态" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.status === '已满足' ? 'success' : '进行中'">
                    {{ scope.row.status }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import type { FormInstance } from 'element-plus'

// 表单引用
const requirementsFormRef = ref<FormInstance>()

// 响应式数据
const requirementsConfig = reactive({
  precisionLevel: 'high',
  maxLatency: 100,
  syncPrecision: 95,
  stabilityRating: 5,
  supportedDataTypes: ['视频流', '图像', '传感器数据']
})

// 技术规范数据
const technicalSpecs = ref([
  {
    specName: '时间同步精度',
    description: '确保多源数据在时间维度上的精确对齐',
    requirement: '≤ 10ms',
    status: '已满足'
  },
  {
    specName: '空间配准精度',
    description: '确保视觉与传感器数据在空间上的准确对应',
    requirement: '≤ 0.5m',
    status: '已满足'
  },
  {
    specName: '数据融合延迟',
    description: '从数据输入到融合结果输出的时间间隔',
    requirement: '≤ 100ms',
    status: '进行中'
  },
  {
    specName: '系统可扩展性',
    description: '支持添加新的数据类型和融合算法',
    requirement: '模块化设计',
    status: '已满足'
  },
  {
    specName: '故障恢复能力',
    description: '系统故障后自动恢复正常运行的能力',
    requirement: '≤ 30s',
    status: '进行中'
  }
])

// 进度条颜色
const progressColor = {
  '0%': '#108ee9',
  '100%': '#87d068'
}

// 保存要求配置
const saveRequirements = () => {
  requirementsFormRef.value?.validate((valid) => {
    if (valid) {
      ElMessage.success('要求配置保存成功')
    }
  })
}

// 重置要求配置
const resetRequirements = () => {
  requirementsFormRef.value?.resetFields()
  ElMessage.info('配置已重置')
}
</script>

<style scoped>
.data-fusion-requirements {
  background-color: #012136;
  padding: 20px;
  min-height: 100vh;
}

.custom-card {
  background-color: #022c46;
  border: none;
  border-radius: 8px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.3);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0;
}

.card-title {
  font-size: 18px;
  font-weight: bold;
  color: #a3c8e0;
}

.card-description {
  font-size: 14px;
  color: #6e96b3;
}

.sub-card {
  background-color: #033454;
  border: none;
  border-radius: 6px;
  margin-bottom: 20px;
}

.sub-card-header {
  padding: 0;
}

.sub-card-header span {
  font-size: 16px;
  font-weight: 600;
  color: #a3c8e0;
}

.requirements-form {
  color: #a3c8e0;
}

.requirements-form .el-form-item__label {
  color: #a3c8e0;
}

.suffix-text {
  margin-left: 8px;
  color: #a3c8e0;
}

.metrics-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.metric-item {
  background-color: #022c46;
  padding: 15px;
  border-radius: 6px;
}

.metric-label {
  font-size: 14px;
  color: #6e96b3;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 18px;
  font-weight: bold;
  color: #a3c8e0;
  margin-bottom: 5px;
}

.metric-desc {
  font-size: 12px;
  color: #6e96b3;
}

.mb-4 {
  margin-bottom: 16px;
}

.mr-2 {
  margin-right: 8px;
}

:deep(.el-input__wrapper) {
  background-color: #012136;
  border-color: #165d8c;
}

:deep(.el-input__wrapper:hover) {
  border-color: #1a73a9;
  box-shadow: 0 0 0 1px rgba(26, 115, 169, 0.2);
}

:deep(.el-input__inner) {
  color: #a3c8e0;
}

:deep(.el-select__wrapper) {
  background-color: #012136;
  border-color: #165d8c;
}

:deep(.el-select__wrapper:hover) {
  border-color: #1a73a9;
  box-shadow: 0 0 0 1px rgba(26, 115, 169, 0.2);
}

:deep(.el-select__placeholder) {
  color: #6e96b3;
}

:deep(.el-select__input) {
  color: #a3c8e0;
}

:deep(.el-select-dropdown) {
  background-color: #022c46;
  border-color: #165d8c;
}

:deep(.el-select-dropdown__item) {
  color: #a3c8e0;
}

:deep(.el-select-dropdown__item:hover) {
  background-color: #033454;
}

:deep(.el-select-dropdown__item.selected) {
  background-color: #023c5a;
  color: #a3c8e0;
}

:deep(.el-slider__runway) {
  background-color: #012136;
}

:deep(.el-slider__bar) {
  background-color: #108ee9;
}

:deep(.el-slider__button) {
  border-color: #108ee9;
}

:deep(.el-slider__button:hover) {
  border-color: #40a9ff;
  box-shadow: 0 0 0 5px rgba(64, 169, 255, 0.1);
}

:deep(.el-slider__input) {
  color: #a3c8e0;
}

:deep(.el-slider__input .el-input__wrapper) {
  background-color: #012136;
  border-color: #165d8c;
}

:deep(.el-checkbox__label) {
  color: #a3c8e0;
}

:deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background-color: #108ee9;
  border-color: #108ee9;
}

:deep(.el-checkbox__input.is-checked + .el-checkbox__label) {
  color: #a3c8e0;
}

:deep(.el-table) {
  color: #a3c8e0;
}

:deep(.el-table__header-wrapper th) {
  background-color: #022c46;
  color: #a3c8e0;
  font-weight: 600;
  border-bottom-color: #165d8c;
}

:deep(.el-table__body-wrapper tr) {
  background-color: #033454;
}

:deep(.el-table__body-wrapper tr:hover > td) {
  background-color: #023c5a;
}

:deep(.el-table__body-wrapper tr:nth-child(even)) {
  background-color: #023c5a;
}

:deep(.el-table__body-wrapper tr:nth-child(even):hover > td) {
  background-color: #02486c;
}

:deep(.el-table__body-wrapper td) {
  border-bottom-color: #165d8c;
}

:deep(.el-button--primary) {
  background-color: #108ee9;
  border-color: #108ee9;
}

:deep(.el-button--primary:hover) {
  background-color: #40a9ff;
  border-color: #40a9ff;
}

:deep(.el-button) {
  background-color: #033454;
  border-color: #165d8c;
  color: #a3c8e0;
}

:deep(.el-button:hover) {
  background-color: #023c5a;
  border-color: #1a73a9;
  color: #a3c8e0;
}

/* 响应式设计 */
@media screen and (max-width: 1200px) {
  .el-row {
    flex-direction: column;
  }
  
  .el-col {
    width: 100% !important;
  }
  
  .sub-card {
    margin-bottom: 20px;
  }
}

@media screen and (max-width: 768px) {
  .data-fusion-requirements {
    padding: 10px;
  }
  
  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .requirements-form .el-form-item {
    margin-bottom: 20px;
  }
  
  .metrics-container {
    gap: 15px;
  }
  
  .metric-item {
    padding: 12px;
  }
  
  .metric-value {
    font-size: 16px;
  }
}
</style>