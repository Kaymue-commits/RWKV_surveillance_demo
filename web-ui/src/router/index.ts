import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', component: () => import('../views/Dashboard.vue') },
  { path: '/data-access', component: () => import('../views/DataAccess.vue') },
  // 新增：模块一的三个子模块路由
  { path: '/data-access/visible', component: () => import('../views/VisibleModule.vue') },
  { path: '/data-access/thermal', component: () => import('../views/ThermalModule.vue') },
  { path: '/data-access/stream', component: () => import('../views/RealtimeStreamModule.vue') },
  { path: '/data-fusion', component: () => import('../views/DataFusion.vue') },
  { path: '/ai-engine', component: () => import('../views/AIEngine.vue') },
  { path: '/storage', component: () => import('../views/StorageManagement.vue') },
  { path: '/results-alarm', component: () => import('../views/ResultsAlarm.vue') },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router