<template>
  <el-config-provider>
    <!-- 顶部导航栏 -->
    <el-header class="topbar">
      <div class="brand">智能巡检分析系统</div>
      <el-menu mode="horizontal" :default-active="topActive" class="topmenu" @select="onTopSelect">
        <el-menu-item index="overview">
          <el-icon><Monitor /></el-icon>
          <span>全局总览</span>
        </el-menu-item>
        <el-menu-item index="archive">
          <el-icon><Folder /></el-icon>
          <span>设备档案库</span>
        </el-menu-item>
        <el-menu-item index="holographic">
          <el-icon><Connection /></el-icon>
          <span>设备全息档案</span>
        </el-menu-item>
        <el-menu-item index="health">
          <el-icon><MagicStick /></el-icon>
          <span>健康与寿命</span>
        </el-menu-item>
        <el-menu-item index="diagnosis">
          <el-icon><Cpu /></el-icon>
          <span>故障诊断</span>
        </el-menu-item>
        <el-menu-item index="reports">
          <el-icon><Bell /></el-icon>
          <span>报表与告警</span>
        </el-menu-item>
      </el-menu>
      <div class="top-actions">
        <el-tag type="success">页面加载 ≤3秒</el-tag>
        <el-divider direction="vertical" />
        <el-switch v-model="alarmEnabled" inline-prompt active-text="告警开" inactive-text="告警关" />
        <el-button type="danger" plain @click="triggerAlarm">模拟告警</el-button>
      </div>
    </el-header>

    <!-- 详情头部区块 -->
    <div class="detail-header">
      <div class="title-line">
        <div class="main-title">智能巡检分析系统</div>
        <div class="sub-title">{{ nowText }}</div>
      </div>
      <div class="status-line">
        <el-tag type="success" effect="dark" style="font-size: 16px; padding: 12px 16px; margin: 0 8px;">健康评分：优秀</el-tag>
        <el-tag type="info" effect="dark" style="font-size: 16px; padding: 12px 16px; margin: 0 8px;">实时诊断延迟 ≤100ms</el-tag>
        <el-tag type="warning" effect="dark" style="font-size: 16px; padding: 12px 16px; margin: 0 8px;">保留期 ≥3个月</el-tag>
      </div>
    </div>

    <!-- 主内容区：左侧纵向模块列表 + 右侧内容 -->
    <el-container class="content">
      <el-aside width="220px" class="aside">
        <el-menu class="side-menu" :default-active="activeMenu" router @select="onSideSelect">
          <el-menu-item index="/dashboard">
            <el-icon class="white-icon"><Monitor /></el-icon>
            <span>电站设备总览</span>
          </el-menu-item>
          <!-- 将模块一改为子菜单结构 -->
          <el-sub-menu index="module-1">
            <template #title>
              <el-icon class="white-icon"><Connection /></el-icon>
              <span>数据接入与采集</span>
            </template>
            <el-menu-item index="/data-access">
              <span>总览与接入配置</span>
            </el-menu-item>
            <el-menu-item index="/data-access/visible">
              <span>可见光图像子模块</span>
            </el-menu-item>
            <el-menu-item index="/data-access/thermal">
              <span>热成像图像子模块</span>
            </el-menu-item>
            <el-menu-item index="/data-access/stream">
              <span>实时视频流子模块</span>
            </el-menu-item>
            <el-menu-item index="/data-access/sensor-data">
              <span>实时传感数据子模块</span>
            </el-menu-item>
          </el-sub-menu>
          <!-- 模块二改为子菜单结构 -->
          <el-sub-menu index="module-2">
            <template #title>
              <el-icon class="white-icon"><Cpu /></el-icon>
              <span>数据融合与预处理</span>
            </template>
            <el-menu-item index="/data-fusion">
              <span>总览与配置</span>
            </el-menu-item>
            <el-menu-item index="/data-fusion/spatial-temporal">
              <span>时空对齐</span>
            </el-menu-item>
            <el-menu-item index="/data-fusion/feature-extraction">
              <span>特征提取与融合</span>
            </el-menu-item>
            <el-menu-item index="/data-fusion/data-storage">
              <span>数据存储与交互</span>
            </el-menu-item>
            <el-menu-item index="/data-fusion/requirements">
              <span>数据融合技术要求</span>
            </el-menu-item>
          </el-sub-menu>
          <!-- 模块三改为子菜单结构 -->
          <el-sub-menu index="module-3">
            <template #title>
              <el-icon class="white-icon"><MagicStick /></el-icon>
              <span>AI分析与诊断引擎</span>
            </template>
            <el-menu-item index="/ai-engine/overview">
              <span>AI引擎总览</span>
            </el-menu-item>
            <el-menu-item index="/ai-engine/fault-diagnosis">
              <span>变压器故障诊断</span>
            </el-menu-item>
            <el-menu-item index="/ai-engine/fault-forecast">
              <span>故障预测</span>
            </el-menu-item>
            <el-menu-item index="/ai-engine/display-interaction">
              <span>展示与交互</span>
            </el-menu-item>
            <el-menu-item index="/ai-engine/image-generation">
              <span>图像生成</span>
            </el-menu-item>
            <el-menu-item index="/ai-engine/model-management">
              <span>模型管理与配置</span>
            </el-menu-item>
            <el-menu-item index="/ai-engine/inference-service">
              <span>推理服务接口</span>
            </el-menu-item>
            <el-menu-item index="/ai-engine/performance-monitor">
              <span>性能监控与优化</span>
            </el-menu-item>
          </el-sub-menu>
          <!-- 模块四改为子菜单结构 -->
          <el-sub-menu index="module-4">
            <template #title>
              <el-icon class="white-icon"><Folder /></el-icon>
              <span>数据存储与管理</span>
            </template>
            <el-menu-item index="/storage">
              <span>存储管理总览</span>
            </el-menu-item>
            <el-menu-item index="/storage/data-hierarchy">
              <span>数据分层管理</span>
            </el-menu-item>
            <el-menu-item index="/storage/retention-policy">
              <span>数据保留策略</span>
            </el-menu-item>
            <el-menu-item index="/storage/backup-restore">
              <span>备份与恢复机制</span>
            </el-menu-item>
          </el-sub-menu>
          <el-menu-item index="/results-alarm">
            <el-icon class="white-icon"><Bell /></el-icon>
            <span>结果展示与告警交互</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>

    <!-- 告警弹窗 -->
    <el-dialog v-model="alarmDialog" title="多级告警" width="520">
      <el-alert title="一级告警：温度异常" type="error" show-icon />
      <el-divider />
      <el-alert title="二级告警：SF₆压力波动" type="warning" show-icon />
      <template #footer>
        <el-button @click="alarmDialog = false">关闭</el-button>
        <el-button type="primary">确认并派单</el-button>
      </template>
    </el-dialog>
  </el-config-provider>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Monitor, Connection, Cpu, MagicStick, Folder, Bell } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const alarmEnabled = ref(true)
const alarmDialog = ref(false)
const topActive = ref('overview')

const nowText = computed(() => {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hh = String(d.getHours()).padStart(2, '0')
  const mm = String(d.getMinutes()).padStart(2, '0')
  const ss = String(d.getSeconds()).padStart(2, '0')
  return `${y}-${m}-${day} ${hh}:${mm}:${ss}`
})

const activeMenu = computed(() => route.path || '/dashboard')

watch(() => route.path, (p) => {
  if (!p) router.replace('/dashboard')
})

function onTopSelect(key: string) {
  if (key === 'overview') router.push('/dashboard')
  if (key === 'diagnosis') router.push('/ai-engine/fault-diagnosis')
  if (key === 'reports') router.push('/results-alarm')
}

function onSideSelect(index: string) {
  router.push(index)
}

function triggerAlarm() {
  if (!alarmEnabled.value) return
  alarmDialog.value = true
}

onMounted(() => {
  if (!route.path) router.replace('/dashboard')
})
</script>

<style scoped>
/* 主要布局样式 */
.topbar { height: 60px; background: #012136; color: #ffffff; display: flex; align-items: center; padding: 0 20px; border-bottom: 1px solid #024a70; }
.brand { font-weight: bold; font-size: 18px; color: #ffffff; margin-right: 16px; }
.topmenu { flex: 1; background: transparent; border-bottom: none; margin: 0 40px; }
.topmenu :deep(.el-menu-item) {
  color: #ffffff;
}
.top-actions { display: flex; align-items: center; gap: 10px; }
.detail-header { background: #012136; padding: 20px; border: 1px solid #024a70; }
.title-line { display: flex; justify-content: space-between; align-items: baseline; }
.main-title { font-size: 20px; font-weight: bold; color: #ffffff; }
.sub-title { font-size: 13px; color: #ffffff; }
.status-line { margin-top: 8px; display: flex; gap: 12px; }
.content { min-height: calc(100vh - 64px - 120px); }
.aside { background: #012136; color: #ffffff; border-right: 1px solid #024a70; }
.side-menu { border-right: none; background: transparent; }
/* 侧边菜单文本设置为纯白加粗，提高对比度与可读性 */
.side-menu :deep(.el-sub-menu__title),
.side-menu :deep(.el-menu-item) {
  color: #ffffff;
  font-weight: bold;
}

/* 统一模块图标为白色显示样式 */
:deep(.white-icon) {
  color: #ffffff !important;
  font-size: 18px;
}

/* 顶部导航栏图标也使用白色 */
.topmenu :deep(.el-icon) {
  color: #ffffff !important;
}

/* 确保图标在不同背景下都清晰可见 */
:deep(.el-icon) {
  filter: drop-shadow(0 0 2px rgba(255, 255, 255, 0.3));
}
.side-menu :deep(.el-menu-item span),
.side-menu :deep(.el-sub-menu__title span) { color: #FFFFFF; font-weight: bold; }
/* 激活项同样保持白色加粗，覆盖默认高亮颜色 */
.side-menu :deep(.el-menu-item.is-active span) { color: #FFFFFF !important; font-weight: bold !important; }
.side-menu :deep(.el-menu-item) span { margin-left: 8px; }
.main { background: #012136; padding: 12px 16px; }

/* Element Plus 组件样式覆盖 */
:deep(.el-menu) {
  background-color: #012136;
  color: #ffffff;
}
:deep(.el-menu-item) {
  color: #ffffff;
  background-color: #012136;
}
:deep(.el-menu-item.is-active) {
  color: #ffffff;
  background-color: #023c5a;
}
:deep(.el-tag) {
  color: #ffffff;
}
:deep(.el-switch) {
  --el-switch-on-color: #409eff;
  --el-switch-off-color: #444;
}
:deep(.el-button) {
  background-color: #023c5a;
  color: #ffffff;
  border-color: #024a70;
}
</style>