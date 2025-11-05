import { createApp } from 'vue'
import App from './App.vue'
import router from './router/index'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import { Menu, HomeFilled, DataLine, WarningFilled, Setting, Bell, Search, Filter, Download, Refresh, Plus, Edit, Delete, View, InfoFilled, Check, Close, ArrowRight, ArrowLeft, ZoomIn, ZoomOut, PieChart } from '@element-plus/icons-vue'

const app = createApp(App)
// 注册Element Plus图标
const icons = {
  Menu,
  HomeFilled,
  DataLine,
  WarningFilled,

  Setting,
  Bell,
  Search,
  Filter,
  Download,
  Refresh,
  Plus,
  Edit,
  Delete,
  View,
  InfoFilled,
  Check,
  Close,
  ArrowRight,
  ArrowLeft,
  ZoomIn,
  ZoomOut,


  PieChart
}

for (const [key, component] of Object.entries(icons)) {
  app.component(key, component)
}
app.use(router)
app.use(ElementPlus)
app.mount('#app')
