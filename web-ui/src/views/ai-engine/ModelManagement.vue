<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>模型管理与配置</span>
          <el-button type="primary" size="small" @click="handleAddModel">添加新模型</el-button>
        </div>
      </template>
      
      <div class="model-management">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="已部署模型">
            <div class="model-actions">
              <el-input v-model="searchQuery" placeholder="搜索模型名称" clearable style="width: 300px; margin-bottom: 15px;">
                <template #append>
                  <el-button @click="handleSearch">搜索</el-button>
                </template>
              </el-input>
              <el-button type="success" size="small" @click="refreshModelList">刷新列表</el-button>
            </div>
            <el-table :data="filteredModels" style="width: 100%" border>
              <el-table-column prop="modelName" label="模型名称" width="200" />
              <el-table-column prop="modelType" label="模型类型" width="120">
                <template #default="scope">
                  <el-tag :type="getModelTypeTag(scope.row.modelType)">{{ scope.row.modelType }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="version" label="版本" width="100" />
              <el-table-column prop="status" label="状态" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.status === 'running' ? 'success' : 'warning'">{{ scope.row.statusText }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="deployTime" label="部署时间" />
              <el-table-column prop="performance" label="性能指标" width="150">
                <template #default="scope">
                  <el-progress :percentage="scope.row.performance" :format="() => `${scope.row.performance}%`" size="small" />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="240" fixed="right">
                <template #default="scope">
                  <el-button size="small" type="primary" text @click="handleModelConfig(scope.row)">配置</el-button>
                  <el-button size="small" type="danger" text @click="handleStopModel(scope.row)">
                    {{ scope.row.status === 'running' ? '停用' : '启用' }}
                  </el-button>
                  <el-button size="small" type="info" text @click="showModelDetails(scope.row)">详情</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
          
          <el-tab-pane label="模型配置">
            <el-form :model="modelConfig" label-width="120px" :rules="configRules" ref="configFormRef">
              <el-form-item label="推理服务地址" prop="serviceUrl">
                <el-input v-model="modelConfig.serviceUrl" placeholder="http://localhost:8080" />
              </el-form-item>
              <el-form-item label="模型加载方式" prop="loadMode">
                <el-radio-group v-model="modelConfig.loadMode">
                  <el-radio label="lazy">延迟加载</el-radio>
                  <el-radio label="eager">启动时加载</el-radio>
                </el-radio-group>
              </el-form-item>
              <el-form-item label="资源限制(GB)" prop="memoryLimit">
                <el-input-number v-model="modelConfig.memoryLimit" :min="1" :max="128" placeholder="内存限制(GB)" />
              </el-form-item>
              <el-form-item label="批处理大小" prop="batchSize">
                <el-input-number v-model="modelConfig.batchSize" :min="1" :max="100" />
              </el-form-item>
              <el-form-item label="缓存策略">
                <el-select v-model="modelConfig.cacheStrategy" placeholder="选择缓存策略">
                  <el-option label="无缓存" value="none" />
                  <el-option label="内存缓存" value="memory" />
                  <el-option label="磁盘缓存" value="disk" />
                </el-select>
              </el-form-item>
              <el-form-item label="日志级别">
                <el-select v-model="modelConfig.logLevel" placeholder="选择日志级别">
                  <el-option label="ERROR" value="error" />
                  <el-option label="WARN" value="warn" />
                  <el-option label="INFO" value="info" />
                  <el-option label="DEBUG" value="debug" />
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleSaveConfig">保存配置</el-button>
                <el-button @click="resetConfig">重置</el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
    
    <!-- 模型详情对话框 -->
    <el-dialog v-model="modelDetailVisible" title="模型详情" width="700px">
      <el-descriptions :column="1" border v-if="selectedModel">
        <el-descriptions-item label="模型名称">{{ selectedModel.modelName }}</el-descriptions-item>
        <el-descriptions-item label="模型类型">{{ selectedModel.modelType }}</el-descriptions-item>
        <el-descriptions-item label="版本">{{ selectedModel.version }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ selectedModel.statusText }}</el-descriptions-item>
        <el-descriptions-item label="部署时间">{{ selectedModel.deployTime }}</el-descriptions-item>
        <el-descriptions-item label="性能指标">{{ selectedModel.performance }}%</el-descriptions-item>
        <el-descriptions-item label="模型路径">{{ selectedModel.modelPath || 'N/A' }}</el-descriptions-item>
        <el-descriptions-item label="参数量">{{ selectedModel.params || 'N/A' }}</el-descriptions-item>
        <el-descriptions-item label="描述">{{ selectedModel.description || '无描述' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="modelDetailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
    
    <!-- 添加模型对话框 -->
    <el-dialog v-model="addModelVisible" title="添加新模型" width="600px">
      <el-form :model="newModel" label-width="120px" :rules="newModelRules" ref="newModelFormRef">
        <el-form-item label="模型名称" prop="modelName">
          <el-input v-model="newModel.modelName" placeholder="请输入模型名称" />
        </el-form-item>
        <el-form-item label="模型类型" prop="modelType">
          <el-select v-model="newModel.modelType" placeholder="选择模型类型">
            <el-option label="RWKV" value="RWKV" />
            <el-option label="Transformer" value="Transformer" />
            <el-option label="ComputerVision" value="ComputerVision" />
            <el-option label="Other" value="Other" />
          </el-select>
        </el-form-item>
        <el-form-item label="版本" prop="version">
          <el-input v-model="newModel.version" placeholder="请输入版本号" />
        </el-form-item>
        <el-form-item label="模型文件" prop="modelFile">
          <el-upload
            class="upload-demo"
            drag
            action=""
            :auto-upload="false"
            :on-change="handleFileChange"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">拖放文件到此处，或<em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">
                支持 .onnx, .model, .pth 格式文件
              </div>
            </template>
          </el-upload>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newModel.description" type="textarea" rows="3" placeholder="请输入模型描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addModelVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitNewModel">确认添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'

const activeTab = ref('已部署模型')
const searchQuery = ref('')
const modelDetailVisible = ref(false)
const addModelVisible = ref(false)
const selectedModel = ref<any>(null)
const configFormRef = ref()
const newModelFormRef = ref()

// 模型列表数据
const deployedModels = ref([
  {
    modelName: 'RWKV-v7.00',
    modelType: 'RWKV',
    version: '7.0.0',
    status: 'running',
    statusText: '运行中',
    deployTime: '2024-01-15 14:30:00',
    performance: 92,
    modelPath: '/models/rwkv-v7.00',
    params: '1.4B',
    description: 'RWKV v7.00 通用语言模型'
  },
  {
    modelName: 'Transformer-XL',
    modelType: 'Transformer',
    version: '2.3.1',
    status: 'idle',
    statusText: '空闲',
    deployTime: '2024-01-10 09:15:00',
    performance: 88,
    modelPath: '/models/transformer-xl-2.3.1',
    params: '300M',
    description: 'Transformer-XL 长文本理解模型'
  },
  {
    modelName: 'YOLOv8',
    modelType: 'ComputerVision',
    version: '8.1.0',
    status: 'running',
    statusText: '运行中',
    deployTime: '2024-01-12 16:45:00',
    performance: 95,
    modelPath: '/models/yolov8-8.1.0',
    params: '68M',
    description: 'YOLOv8 目标检测模型'
  }
])

// 模型配置
const modelConfig = reactive({
  serviceUrl: 'http://localhost:8081',
  loadMode: 'lazy',
  memoryLimit: 8,
  batchSize: 4,
  cacheStrategy: 'memory',
  logLevel: 'info'
})

// 新模型表单
const newModel = reactive({
  modelName: '',
  modelType: '',
  version: '',
  modelFile: null,
  description: ''
})

// 配置表单验证规则
const configRules = {
  serviceUrl: [
    { required: true, message: '请输入推理服务地址', trigger: 'blur' },
    { type: 'url', message: '请输入有效的URL地址', trigger: 'blur' }
  ],
  memoryLimit: [
    { required: true, message: '请输入内存限制', trigger: 'blur' },
    { type: 'number', min: 1, message: '内存限制至少为1GB', trigger: 'blur' }
  ],
  batchSize: [
    { required: true, message: '请输入批处理大小', trigger: 'blur' },
    { type: 'number', min: 1, max: 100, message: '批处理大小应在1-100之间', trigger: 'blur' }
  ]
}

// 新模型表单验证规则
const newModelRules = {
  modelName: [
    { required: true, message: '请输入模型名称', trigger: 'blur' },
    { min: 1, max: 50, message: '模型名称长度应在1-50个字符之间', trigger: 'blur' }
  ],
  modelType: [
    { required: true, message: '请选择模型类型', trigger: 'change' }
  ],
  version: [
    { required: true, message: '请输入版本号', trigger: 'blur' }
  ],
  modelFile: [
    { required: true, message: '请选择模型文件', trigger: 'change' }
  ]
}

// 搜索过滤后的模型列表
const filteredModels = computed(() => {
  if (!searchQuery.value) return deployedModels.value
  const query = searchQuery.value.toLowerCase()
  return deployedModels.value.filter(model => 
    model.modelName.toLowerCase().includes(query)
  )
})

// 根据模型类型获取标签类型
const getModelTypeTag = (type: string) => {
  const typeMap: Record<string, string> = {
    'RWKV': 'primary',
    'Transformer': 'success',
    'ComputerVision': 'info',
    'Other': 'warning'
  }
  return typeMap[type] || 'default'
}

// 处理添加模型按钮点击
const handleAddModel = () => {
  // 重置表单
  newModel.modelName = ''
  newModel.modelType = ''
  newModel.version = ''
  newModel.modelFile = null
  newModel.description = ''
  addModelVisible.value = true
}

// 处理文件选择
const handleFileChange = (file: any) => {
  // 验证文件类型
  const validTypes = ['.onnx', '.model', '.pth']
  const isValid = validTypes.some(type => file.name.toLowerCase().endsWith(type))
  if (!isValid) {
    ElMessage.error('请选择有效的模型文件（.onnx, .model, .pth）')
    return false
  }
  newModel.modelFile = file.raw
  return true
}

// 提交新模型
const handleSubmitNewModel = async () => {
  try {
    await newModelFormRef.value.validate()
    
    // 模拟提交到服务器
    ElMessage({ message: '模型添加成功', type: 'success' })
    
    // 添加到本地列表（模拟）
    const newModelData = {
      modelName: newModel.modelName,
      modelType: newModel.modelType,
      version: newModel.version,
      status: 'idle',
      statusText: '空闲',
      deployTime: new Date().toLocaleString(),
      performance: 0,
      modelPath: `/models/${newModel.modelName.toLowerCase().replace(/\s+/g, '-')}`,
      params: 'Unknown',
      description: newModel.description
    }
    deployedModels.value.push(newModelData)
    
    addModelVisible.value = false
  } catch (error) {
    ElMessage.error('表单验证失败，请检查输入')
  }
}

// 处理模型配置
const handleModelConfig = (model: any) => {
  ElMessage(`配置模型: ${model.modelName}`)
  activeTab.value = '模型配置'
}

// 处理模型启停
const handleStopModel = (model: any) => {
  const action = model.status === 'running' ? '停用' : '启用'
  ElMessageBox.confirm(
    `确定要${action}模型「${model.modelName}」吗？`,
    '确认操作',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(() => {
    // 模拟状态切换
    model.status = model.status === 'running' ? 'idle' : 'running'
    model.statusText = model.status === 'running' ? '运行中' : '空闲'
    ElMessage({ message: `${action}成功`, type: 'success' })
  }).catch(() => {
    ElMessage({ message: '已取消操作', type: 'info' })
  })
}

// 显示模型详情
const showModelDetails = (model: any) => {
  selectedModel.value = model
  modelDetailVisible.value = true
}

// 保存配置
const handleSaveConfig = async () => {
  try {
    await configFormRef.value.validate()
    
    // 模拟保存配置到服务器
    ElMessage({ message: '配置保存成功', type: 'success' })
  } catch (error) {
    ElMessage.error('表单验证失败，请检查输入')
  }
}

// 重置配置
const resetConfig = () => {
  configFormRef.value.resetFields()
}

// 搜索模型
const handleSearch = () => {
  ElMessage.info(`搜索结果: "${searchQuery.value}"`)
}

// 刷新模型列表
const refreshModelList = () => {
  // 模拟从服务器刷新数据
  ElMessage({ message: '模型列表已刷新', type: 'info' })
}
</script>

<style scoped>
.page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.model-management {
  margin-top: 20px;
}
</style>