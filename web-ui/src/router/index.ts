import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', component: () => import('../views/Dashboard.vue') },
  { path: '/data-access', component: () => import('../views/DataAccess.vue') },
  // 新增：模块一的四个子模块路由
  { path: '/data-access/visible', component: () => import('../views/VisibleModule.vue') },
  { path: '/data-access/thermal', component: () => import('../views/ThermalModule.vue') },
  { path: '/data-access/stream', component: () => import('../views/RealtimeStreamModule.vue') },
  { path: '/data-access/sensor-data', component: () => import('../views/RealtimeSensorData.vue') },
  { path: '/data-fusion', component: () => import('../views/DataFusion.vue') },
  // 新增：模块二的子模块路由
  { path: '/data-fusion/spatial-temporal', component: () => import('../views/data-fusion/SpatialTemporalAlignment.vue') },
  { path: '/data-fusion/spatial-temporal/real-time-monitoring', component: () => import('../views/data-fusion/RealTimeFusionMonitoring.vue') },
  { path: '/data-fusion/feature-extraction', component: () => import('../views/data-fusion/FeatureExtraction.vue') },
  { path: '/data-fusion/data-storage', component: () => import('../views/data-fusion/DataStorage.vue') },
  { path: '/data-fusion/requirements', component: () => import('../views/data-fusion/DataFusionRequirements.vue') },
  { path: '/data-fusion/transformer-scenario', component: () => import('../views/data-fusion/TransformerScenario.vue') },
  { path: '/ai-engine', redirect: '/ai-engine/overview' },
  { path: '/ai-engine/overview', component: () => import('../views/AIEngine.vue') },
  { path: '/ai-engine/fault-diagnosis', component: () => import('../views/AIEngine.vue') },
  { path: '/ai-engine/fault-forecast', component: () => import('../views/AIEngine.vue') },
  { path: '/ai-engine/display-interaction', component: () => import('../views/AIEngine.vue') },
  { path: '/ai-engine/model-management', component: () => import('../views/ai-engine/ModelManagement.vue') },
  { path: '/ai-engine/inference-service', component: () => import('../views/ai-engine/InferenceService.vue') },
  { path: '/ai-engine/performance-monitor', component: () => import('../views/ai-engine/PerformanceMonitor.vue') },
  { path: '/ai-engine/image-generation', component: () => import('../views/ImageGeneration.vue') },
  { path: '/storage', component: () => import('../views/StorageManagement.vue') },
  { path: '/storage/data-hierarchy', component: () => import('../views/storage/DataHierarchy.vue') },
  { path: '/storage/retention-policy', component: () => import('../views/storage/RetentionPolicy.vue') },
  { path: '/storage/backup-restore', component: () => import('../views/storage/BackupRestore.vue') },
  { path: '/results-alarm', component: () => import('../views/ResultsAlarm.vue') },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router