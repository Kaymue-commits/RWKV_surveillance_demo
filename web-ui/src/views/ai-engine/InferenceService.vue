<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>推理服务接口</span>
          <el-button type="success" size="small" @click="testConnection" :loading="connectionTesting">
            <el-icon v-if="!connectionTesting"><Check /></el-icon>
            <el-icon v-else><Loading /></el-icon>
            测试连接
          </el-button>
        </div>
      </template>
      
      <div class="inference-service">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="接口概览">
            <div class="service-info">
              <el-descriptions :column="1" border>
                <el-descriptions-item label="服务状态">
                  <el-tag :type="serviceStatus.type">{{ serviceStatus.text }}</el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="服务地址">
                  <el-input v-model="serviceConfig.url" placeholder="http://localhost:8080/api/v1" />
                </el-descriptions-item>
                <el-descriptions-item label="最大并发数">
                  {{ serviceStats.maxConcurrent }}
                </el-descriptions-item>
                <el-descriptions-item label="当前连接数">
                  {{ serviceStats.currentConnections }}
                </el-descriptions-item>
                <el-descriptions-item label="平均响应时间">
                  {{ serviceStats.avgResponseTime }}ms
                </el-descriptions-item>
                <el-descriptions-item label="可用性">
                  {{ serviceStats.availability }}%
                </el-descriptions-item>
                <el-descriptions-item label="最近检查时间">
                  {{ serviceStats.lastChecked || '未检查' }}
                </el-descriptions-item>
              </el-descriptions>
              
              <!-- 服务健康图表 -->
              <div class="health-chart" v-if="serviceStatus.type === 'success'">
                <h4>服务健康状态</h4>
                <div class="health-indicators">
                  <div class="indicator-item">
                    <el-progress type="dashboard" :percentage="serviceHealth.cpuUsage" :format="() => `${serviceHealth.cpuUsage}%`" />
                    <span>CPU使用率</span>
                  </div>
                  <div class="indicator-item">
                    <el-progress type="dashboard" :percentage="serviceHealth.memoryUsage" :format="() => `${serviceHealth.memoryUsage}%`" />
                    <span>内存使用率</span>
                  </div>
                  <div class="indicator-item">
                    <el-progress type="dashboard" :percentage="serviceHealth.successRate" :format="() => `${serviceHealth.successRate}%`" />
                    <span>成功率</span>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="API文档">
            <div class="api-docs">
              <el-input v-model="apiSearchQuery" placeholder="搜索API" clearable style="width: 300px; margin-bottom: 15px;">
                <template #append>
                  <el-button @click="searchApi">搜索</el-button>
                </template>
              </el-input>
              <el-collapse v-model="activeApi">
                <!-- 图像分析API -->
                <el-collapse-item title="POST /api/v1/analyze/image/rwkv" name="1">
                  <div class="api-detail">
                    <h4>描述：使用RWKV模型分析图像</h4>
                    <p>利用RWKV模型对输入图像进行智能分析，包括温度检测、异常识别等功能。</p>
                    <div class="param-section">
                      <h5>请求参数：</h5>
                      <el-table :data="rwkvApiParams" size="small" border>
                        <el-table-column prop="name" label="参数名" width="150" />
                        <el-table-column prop="type" label="类型" width="120" />
                        <el-table-column prop="required" label="必填" width="80">
                          <template #default="scope">
                            <el-tag :type="scope.row.required ? 'danger' : 'info'" size="small">{{ scope.row.required ? '是' : '否' }}</el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column prop="description" label="描述" />
                      </el-table>
                    </div>
                    <div class="response-section">
                      <h5>返回格式：</h5>
                      <pre><code>{{ rwkvApiResponse }}</code></pre>
                    </div>
                    <div class="api-test-section">
                      <h5>在线测试：</h5>
                      <el-button type="primary" size="small" @click="showApiTestModal('image-analysis')">测试API</el-button>
                    </div>
                  </div>
                </el-collapse-item>
                
                <!-- 数据融合API -->
                <el-collapse-item title="POST /api/v1/data-fusion" name="2">
                  <div class="api-detail">
                    <h4>描述：数据融合分析</h4>
                    <p>整合多源数据（图像、传感器、文本等）进行综合分析，提取关键特征并生成融合结果。</p>
                    <div class="param-section">
                      <h5>请求参数：</h5>
                      <el-table :data="fusionApiParams" size="small" border>
                        <el-table-column prop="name" label="参数名" width="150" />
                        <el-table-column prop="type" label="类型" width="120" />
                        <el-table-column prop="required" label="必填" width="80">
                          <template #default="scope">
                            <el-tag :type="scope.row.required ? 'danger' : 'info'" size="small">{{ scope.row.required ? '是' : '否' }}</el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column prop="description" label="描述" />
                      </el-table>
                    </div>
                    <div class="response-section">
                      <h5>返回格式：</h5>
                      <pre><code>{{ fusionApiResponse }}</code></pre>
                    </div>
                    <div class="api-test-section">
                      <h5>在线测试：</h5>
                      <el-button type="primary" size="small" @click="showApiTestModal('data-fusion')">测试API</el-button>
                    </div>
                  </div>
                </el-collapse-item>
                
                <!-- 文本分析API -->
                <el-collapse-item title="POST /api/v1/analyze/text" name="3">
                  <div class="api-detail">
                    <h4>描述：文本分析</h4>
                    <p>对输入文本进行分析，包括关键词提取、情感分析、主题识别等功能。</p>
                    <div class="param-section">
                      <h5>请求参数：</h5>
                      <el-table :data="textApiParams" size="small" border>
                        <el-table-column prop="name" label="参数名" width="150" />
                        <el-table-column prop="type" label="类型" width="120" />
                        <el-table-column prop="required" label="必填" width="80">
                          <template #default="scope">
                            <el-tag :type="scope.row.required ? 'danger' : 'info'" size="small">{{ scope.row.required ? '是' : '否' }}</el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column prop="description" label="描述" />
                      </el-table>
                    </div>
                    <div class="response-section">
                      <h5>返回格式：</h5>
                      <pre><code>{{ textApiResponse }}</code></pre>
                    </div>
                    <div class="api-test-section">
                      <h5>在线测试：</h5>
                      <el-button type="primary" size="small" @click="showApiTestModal('text-analysis')">测试API</el-button>
                    </div>
                  </div>
                </el-collapse-item>
                
                <!-- 模型状态API -->
                <el-collapse-item title="GET /api/v1/models/status" name="4">
                  <div class="api-detail">
                    <h4>描述：获取模型状态</h4>
                    <p>获取所有已部署模型的运行状态、性能指标等信息。</p>
                    <div class="param-section">
                      <h5>请求参数：</h5>
                      <p>无</p>
                    </div>
                    <div class="response-section">
                      <h5>返回格式：</h5>
                      <pre><code>{{ modelsStatusResponse }}</code></pre>
                    </div>
                    <div class="api-test-section">
                      <h5>在线测试：</h5>
                      <el-button type="primary" size="small" @click="showApiTestModal('models-status')">测试API</el-button>
                    </div>
                  </div>
                </el-collapse-item>
              </el-collapse>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="调用历史">
            <div class="call-history">
              <el-table :data="callHistory" style="width: 100%" border>
                <el-table-column prop="timestamp" label="调用时间" width="180" />
                <el-table-column prop="api" label="API路径" width="300" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === 'success' ? 'success' : 'danger'">{{ scope.row.status }}</el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="responseTime" label="响应时间(ms)" width="120" />
                <el-table-column prop="details" label="详情" width="100">
                  <template #default="scope">
                    <el-button size="small" type="info" text @click="showCallDetails(scope.row)">查看</el-button>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
    
    <!-- API测试对话框 -->
    <el-dialog v-model="apiTestModalVisible" :title="`测试API: ${currentApiTest?.title}`" width="800px">
      <div v-if="currentApiTest" class="api-test-modal">
        <div v-if="currentApiTest.type === 'image-analysis'" class="test-form">
          <el-form label-width="120px">
            <el-form-item label="选择图像">
              <el-upload
                class="upload-demo"
                drag
                action=""
                :auto-upload="false"
                :on-change="handleTestImageChange"
              >
                <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
                <div class="el-upload__text">拖放文件到此处，或<em>点击上传</em></div>
                <template #tip>
                  <div class="el-upload__tip">
                    支持 JPG, PNG, BMP 格式图片
                  </div>
                </template>
              </el-upload>
            </el-form-item>
            <el-form-item label="模型类型">
              <el-select v-model="testParams.model_type" placeholder="选择模型类型">
                <el-option label="RWKV-v7.00" value="rwkv-v7.00" />
                <el-option label="YOLOv8" value="yolov8" />
              </el-select>
            </el-form-item>
            <el-form-item label="温度参数">
              <el-slider v-model="testParams.temperature" :min="0" :max="1" :step="0.1" />
              <div class="slider-value">{{ testParams.temperature }}</div>
            </el-form-item>
          </el-form>
        </div>
        
        <div v-if="currentApiTest.type === 'text-analysis'" class="test-form">
          <el-form label-width="120px">
            <el-form-item label="输入文本">
              <el-input v-model="testParams.text" type="textarea" rows="5" placeholder="请输入要分析的文本" />
            </el-form-item>
            <el-form-item label="分析类型">
              <el-checkbox-group v-model="testParams.analysis_types">
                <el-checkbox label="keywords">关键词提取</el-checkbox>
                <el-checkbox label="sentiment">情感分析</el-checkbox>
                <el-checkbox label="summarize">文本摘要</el-checkbox>
              </el-checkbox-group>
            </el-form-item>
          </el-form>
        </div>
        
        <div v-if="currentApiTest.type === 'data-fusion' || currentApiTest.type === 'models-status'" class="test-form">
          <p>此API无需额外参数，点击下方按钮直接测试。</p>
        </div>
        
        <div class="test-actions">
          <el-button type="primary" @click="executeApiTest" :loading="apiTestLoading">执行测试</el-button>
        </div>
        
        <div v-if="apiTestResult" class="test-result">
          <h4>测试结果：</h4>
          <el-tag :type="apiTestResult.success ? 'success' : 'danger'">
            {{ apiTestResult.success ? '测试成功' : '测试失败' }}
          </el-tag>
          <pre v-if="apiTestResult.data"><code>{{ formatJson(apiTestResult.data) }}</code></pre>
          <p v-if="apiTestResult.error" class="error-message">{{ apiTestResult.error }}</p>
          <p v-if="apiTestResult.responseTime" class="response-time">响应时间：{{ apiTestResult.responseTime }}ms</p>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="apiTestModalVisible = false">关闭</el-button>
      </template>
    </el-dialog>
    
    <!-- 调用详情对话框 -->
    <el-dialog v-model="callDetailsVisible" title="调用详情" width="700px">
      <div v-if="selectedCallDetail" class="call-details">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="调用时间">{{ selectedCallDetail.timestamp }}</el-descriptions-item>
          <el-descriptions-item label="API路径">{{ selectedCallDetail.api }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ selectedCallDetail.status }}</el-descriptions-item>
          <el-descriptions-item label="响应时间">{{ selectedCallDetail.responseTime }}ms</el-descriptions-item>
          <el-descriptions-item label="请求参数">
            <pre v-if="selectedCallDetail.requestParams"><code>{{ formatJson(selectedCallDetail.requestParams) }}</code></pre>
            <p v-else>无</p>
          </el-descriptions-item>
          <el-descriptions-item label="响应结果">
            <pre v-if="selectedCallDetail.response"><code>{{ formatJson(selectedCallDetail.response) }}</code></pre>
            <p v-else>无</p>
          </el-descriptions-item>
        </el-descriptions>
      </div>
      
      <template #footer>
        <el-button @click="callDetailsVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Check, Loading, UploadFilled } from '@element-plus/icons-vue'

// 标签页状态
const activeTab = ref('接口概览')
const activeApi = ref(['1'])

// 服务状态
const serviceStatus = reactive({
  type: 'success',
  text: '正常运行'
})

// 服务配置
const serviceConfig = reactive({
  url: 'http://localhost:8081/api/v1'
})

// 服务统计信息
const serviceStats = reactive({
  maxConcurrent: 100,
  currentConnections: 12,
  avgResponseTime: 156,
  availability: 99.95,
  lastChecked: ''
})

// 服务健康状态
const serviceHealth = reactive({
  cpuUsage: 45,
  memoryUsage: 68,
  successRate: 98.7
})

// API搜索
const apiSearchQuery = ref('')

// 测试连接状态
const connectionTesting = ref(false)

// API测试相关
const apiTestModalVisible = ref(false)
const apiTestLoading = ref(false)
const apiTestResult = ref<any>(null)
const currentApiTest = ref<any>(null)
const testParams = reactive({
  model_type: 'rwkv-v7.00',
  temperature: 0.8,
  text: '',
  analysis_types: ['keywords', 'sentiment']
})

// 调用历史相关
const callDetailsVisible = ref(false)
const selectedCallDetail = ref<any>(null)
const callHistory = ref([
  {
    id: '1',
    timestamp: '2024-01-20 14:30:25',
    api: '/api/v1/analyze/image/rwkv',
    status: 'success',
    responseTime: 187,
    requestParams: { model_type: 'rwkv-v7.00', temperature: 0.8 },
    response: { status: 'success', data: { analysis_result: '正常', confidence: 0.98 } }
  },
  {
    id: '2',
    timestamp: '2024-01-20 14:28:12',
    api: '/api/v1/data-fusion',
    status: 'success',
    responseTime: 245,
    requestParams: { sources: ['image', 'sensor'] },
    response: { status: 'success', data: { fusion_score: 0.92 } }
  },
  {
    id: '3',
    timestamp: '2024-01-20 14:25:36',
    api: '/api/v1/analyze/text',
    status: 'success',
    responseTime: 98,
    requestParams: { text: '设备运行正常', analysis_types: ['sentiment'] },
    response: { status: 'success', data: { sentiment: 'positive', score: 0.95 } }
  },
  {
    id: '4',
    timestamp: '2024-01-20 14:20:18',
    api: '/api/v1/analyze/image/rwkv',
    status: 'error',
    responseTime: 12,
    requestParams: { model_type: 'unknown' },
    response: { status: 'error', message: '模型类型不存在' }
  }
])

// RWKV图像分析API参数
const rwkvApiParams = [
  {
    name: 'image',
    type: 'File',
    required: true,
    description: '待分析的图像文件'
  },
  {
    name: 'model_type',
    type: 'string',
    required: false,
    description: '模型类型，默认使用rwkv-v7.00'
  },
  {
    name: 'temperature',
    type: 'number',
    required: false,
    description: '推理温度参数，默认0.8'
  }
]

// RWKV图像分析API响应格式
const rwkvApiResponse = `{
  "status": "success",
  "data": {
    "analysis_result": "图像分析结果",
    "temperature_data": [35.2, 38.5, 42.1],
    "anomaly_detection": {
      "has_anomaly": false,
      "confidence": 0.95
    },
    "inference_time": 128
  },
  "message": "分析成功"
}`

// 数据融合API参数
const fusionApiParams = [
  {
    name: 'sources',
    type: 'array',
    required: true,
    description: '数据源类型数组，如["image", "sensor", "text"]'
  },
  {
    name: 'image_data',
    type: 'object',
    required: false,
    description: '图像数据（如有）'
  },
  {
    name: 'sensor_data',
    type: 'object',
    required: false,
    description: '传感器数据（如有）'
  },
  {
    name: 'fusion_method',
    type: 'string',
    required: false,
    description: '融合方法，默认使用"weighted"'
  }
]

// 数据融合API响应格式
const fusionApiResponse = `{
  "status": "success",
  "data": {
    "fusion_score": 0.92,
    "key_features": ["温度异常", "振动加剧"],
    "confidence_levels": {
      "image_analysis": 0.89,
      "sensor_analysis": 0.95
    },
    "recommendations": ["建议检查设备温度", "增加监测频率"]
  },
  "message": "融合分析成功"
}`

// 文本分析API参数
const textApiParams = [
  {
    name: 'text',
    type: 'string',
    required: true,
    description: '待分析的文本内容'
  },
  {
    name: 'analysis_types',
    type: 'array',
    required: true,
    description: '分析类型数组，可选值：["keywords", "sentiment", "summarize"]'
  },
  {
    name: 'language',
    type: 'string',
    required: false,
    description: '文本语言，默认自动检测'
  }
]

// 文本分析API响应格式
const textApiResponse = `{
  "status": "success",
  "data": {
    "keywords": ["设备", "温度", "异常"],
    "sentiment": {
      "label": "negative",
      "score": 0.87
    },
    "summary": "设备温度出现异常情况，需要及时处理。",
    "processing_time": 45
  },
  "message": "文本分析成功"
}`

// 模型状态API响应格式
const modelsStatusResponse = `{
  "status": "success",
  "data": {
    "models": [
      {
        "name": "RWKV-v7.00",
        "status": "running",
        "performance": 92,
        "memory_usage": 2.4,
        "requests_count": 156
      },
      {
        "name": "YOLOv8",
        "status": "running",
        "performance": 95,
        "memory_usage": 1.2,
        "requests_count": 89
      }
    ],
    "total_memory_usage": 3.6,
    "total_requests": 245
  },
  "message": "获取模型状态成功"
}`

// 测试连接
const testConnection = async () => {
  connectionTesting.value = true
  serviceStatus.type = 'warning'
  serviceStatus.text = '连接测试中...'
  
  try {
    // 模拟API调用延迟
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    // 模拟成功响应
    serviceStatus.type = 'success'
    serviceStatus.text = '正常运行'
    serviceStats.lastChecked = new Date().toLocaleString()
    serviceStats.currentConnections = Math.floor(Math.random() * 20) + 5
    serviceStats.avgResponseTime = Math.floor(Math.random() * 100) + 100
    
    ElMessage({ message: '连接测试成功', type: 'success' })
  } catch (error) {
    serviceStatus.type = 'danger'
    serviceStatus.text = '连接失败'
    ElMessage({ message: '连接测试失败，请检查服务地址', type: 'error' })
  } finally {
    connectionTesting.value = false
  }
}

// 搜索API
const searchApi = () => {
  // 实际实现中可以根据搜索词过滤API列表
  ElMessage(`搜索API: ${apiSearchQuery.value}`)
}

// 显示API测试对话框
const showApiTestModal = (apiType: string) => {
  // 重置测试参数
  apiTestResult.value = null
  
  // 设置当前测试的API
  switch (apiType) {
    case 'image-analysis':
      currentApiTest.value = { type: apiType, title: '图像分析API' }
      break
    case 'text-analysis':
      currentApiTest.value = { type: apiType, title: '文本分析API' }
      break
    case 'data-fusion':
      currentApiTest.value = { type: apiType, title: '数据融合API' }
      break
    case 'models-status':
      currentApiTest.value = { type: apiType, title: '模型状态API' }
      break
  }
  
  apiTestModalVisible.value = true
}

// 处理测试图像选择
const handleTestImageChange = (file: any) => {
  const validTypes = ['.jpg', '.jpeg', '.png', '.bmp']
  const isValid = validTypes.some(type => file.name.toLowerCase().endsWith(type))
  if (!isValid) {
    ElMessage.error('请选择有效的图像文件（JPG, PNG, BMP）')
    return false
  }
  testParams['image'] = file.raw
  return true
}

// 执行API测试
const executeApiTest = async () => {
  if (!currentApiTest.value) return
  
  apiTestLoading.value = true
  
  try {
    // 模拟API调用延迟
    const startTime = Date.now()
    await new Promise(resolve => setTimeout(resolve, 1000 + Math.random() * 2000))
    
    // 模拟不同API的响应
    let resultData
    switch (currentApiTest.value.type) {
      case 'image-analysis':
        resultData = {
          status: 'success',
          data: {
            analysis_result: '图像分析完成，未发现明显异常',
            temperature_data: [36.5, 37.2, 36.8],
            anomaly_detection: {
              has_anomaly: false,
              confidence: 0.97
            },
            inference_time: Math.floor(Math.random() * 100) + 100
          },
          message: '分析成功'
        }
        break
      case 'text-analysis':
        resultData = {
          status: 'success',
          data: {
            keywords: ['设备', '运行', '正常'],
            sentiment: {
              label: 'positive',
              score: 0.95
            },
            processing_time: Math.floor(Math.random() * 50) + 50
          },
          message: '文本分析成功'
        }
        break
      case 'data-fusion':
        resultData = {
          status: 'success',
          data: {
            fusion_score: 0.93,
            key_features: ['运行状态正常', '参数在预期范围内'],
            confidence_levels: {
              image_analysis: 0.91,
              sensor_analysis: 0.96
            }
          },
          message: '融合分析成功'
        }
        break
      case 'models-status':
        resultData = JSON.parse(modelsStatusResponse)
        break
    }
    
    const responseTime = Date.now() - startTime
    
    // 保存测试结果
    apiTestResult.value = {
      success: resultData.status === 'success',
      data: resultData,
      responseTime
    }
    
    // 添加到调用历史
    addToCallHistory(currentApiTest.value.type, true, responseTime, testParams, resultData)
    
  } catch (error: any) {
    apiTestResult.value = {
      success: false,
      error: error.message || '测试失败，请检查参数或服务状态'
    }
    
    // 添加失败记录到调用历史
    addToCallHistory(currentApiTest.value.type, false, 0, testParams, null)
    
  } finally {
    apiTestLoading.value = false
  }
}

// 添加到调用历史
const addToCallHistory = (apiType: string, success: boolean, responseTime: number, params: any, response: any) => {
  const apiMap: Record<string, string> = {
    'image-analysis': '/api/v1/analyze/image/rwkv',
    'text-analysis': '/api/v1/analyze/text',
    'data-fusion': '/api/v1/data-fusion',
    'models-status': '/api/v1/models/status'
  }
  
  const historyItem = {
    id: Date.now().toString(),
    timestamp: new Date().toLocaleString(),
    api: apiMap[apiType] || apiType,
    status: success ? 'success' : 'error',
    responseTime,
    requestParams: { ...params },
    response
  }
  
  // 添加到历史记录开头
  callHistory.value.unshift(historyItem)
  
  // 限制历史记录数量
  if (callHistory.value.length > 50) {
    callHistory.value = callHistory.value.slice(0, 50)
  }
}

// 显示调用详情
const showCallDetails = (callItem: any) => {
  selectedCallDetail.value = callItem
  callDetailsVisible.value = true
}

// 格式化JSON显示
const formatJson = (data: any) => {
  if (typeof data === 'string') return data
  return JSON.stringify(data, null, 2)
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

.inference-service {
  margin-top: 20px;
}

.service-info {
  margin-top: 10px;
}

.api-docs {
  margin-top: 10px;
}

.api-detail {
  padding: 15px;
  background-color: #023c5a;
  border-radius: 4px;
}

.param-section,
.response-section {
  margin-top: 15px;
}

pre {
  background-color: #012136;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
  font-family: monospace;
  font-size: 14px;
}

h4, h5 {
  color: #ffffff;
  margin: 0 0 10px 0;
}
</style>