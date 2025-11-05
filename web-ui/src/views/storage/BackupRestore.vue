<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>备份与恢复机制</span>
          <el-button type="primary" size="small" @click="createBackup">创建备份</el-button>
        </div>
      </template>
      
      <div class="backup-restore">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="备份管理">
            <div class="backup-controls">
              <el-select v-model="backupType" placeholder="选择备份类型" style="width: 180px; margin-right: 10px;">
                <el-option label="全量备份" value="full" />
                <el-option label="增量备份" value="incremental" />
              </el-select>
              <el-date-picker
                v-model="backupDateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                style="width: 240px;"
              />
              <el-button type="success" size="small" style="margin-left: 10px;">查询</el-button>
            </div>
            
            <el-table :data="backupList" style="width: 100%; margin-top: 16px;" border>
              <el-table-column prop="backupName" label="备份名称" width="250" />
              <el-table-column prop="backupType" label="备份类型" width="120">
                <template #default="scope">
                  <el-tag :type="scope.row.backupType === 'full' ? 'primary' : 'success'">
                    {{ scope.row.backupType === 'full' ? '全量' : '增量' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="backupTime" label="备份时间" />
              <el-table-column prop="size" label="大小" width="120" />
              <el-table-column prop="status" label="状态" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.status === 'completed' ? 'success' : 'warning'">{{ scope.row.statusText }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="180" fixed="right">
                <template #default="scope">
                  <el-button size="small" type="primary" text @click="restoreBackup(scope.row)">恢复</el-button>
                  <el-button size="small" type="danger" text @click="deleteBackup(scope.row)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
          
          <el-tab-pane label="恢复操作">
            <div class="restore-section">
              <h4>从备份恢复</h4>
              <el-form :model="restoreForm" label-width="150px">
                <el-form-item label="选择备份文件">
                  <el-select v-model="restoreForm.backupId" placeholder="选择备份">
                    <el-option 
                      v-for="backup in completedBackups" 
                      :key="backup.id" 
                      :label="backup.backupName + ' - ' + backup.backupTime" 
                      :value="backup.id" 
                    />
                  </el-select>
                </el-form-item>
                <el-form-item label="恢复方式">
                  <el-radio-group v-model="restoreForm.restoreMode">
                    <el-radio label="完全覆盖">完全覆盖</el-radio>
                    <el-radio label="增量恢复">增量恢复</el-radio>
                  </el-radio-group>
                </el-form-item>
                <el-form-item label="验证选项">
                  <el-checkbox v-model="restoreForm.verifyData">恢复后验证数据完整性</el-checkbox>
                </el-form-item>
                <el-form-item>
                  <el-button type="danger" @click="confirmRestore">确认恢复</el-button>
                  <el-button @click="cancelRestore">取消</el-button>
                </el-form-item>
              </el-form>
            </div>
            
            <div class="restore-history" style="margin-top: 30px;">
              <h4>恢复历史</h4>
              <el-table :data="restoreHistory" style="width: 100%;" border>
                <el-table-column prop="restoreTime" label="恢复时间" />
                <el-table-column prop="backupName" label="使用的备份" />
                <el-table-column prop="status" label="状态" width="100">
                  <template #default="scope">
                    <el-tag :type="scope.row.status === 'success' ? 'success' : 'danger'">{{ scope.row.statusText }}</el-tag>
                  </template>
                </el-table-column>
                <el-table-column prop="details" label="详情" />
              </el-table>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'

const activeTab = ref('备份管理')
const backupType = ref('full')
const backupDateRange = ref([])
const isProcessing = ref(false)

const backupList = ref([
  {
    id: 1,
    backupName: 'daily_backup_20240115',
    backupType: 'full',
    backupTime: '2024-01-15 23:00:00',
    size: '124.5 GB',
    status: 'completed',
    statusText: '已完成'
  },
  {
    id: 2,
    backupName: 'incremental_backup_20240116_0600',
    backupType: 'incremental',
    backupTime: '2024-01-16 06:00:00',
    size: '15.2 GB',
    status: 'completed',
    statusText: '已完成'
  },
  {
    id: 3,
    backupName: 'incremental_backup_20240116_1200',
    backupType: 'incremental',
    backupTime: '2024-01-16 12:00:00',
    size: '12.8 GB',
    status: 'completed',
    statusText: '已完成'
  }
])

const completedBackups = ref(backupList.value.filter(b => b.status === 'completed'))

const restoreForm = reactive({
  backupId: '',
  restoreMode: '完全覆盖',
  verifyData: true
})

const restoreHistory = ref([
  {
    id: 1,
    restoreTime: '2024-01-14 15:30:00',
    backupName: 'daily_backup_20240113',
    status: 'success',
    statusText: '成功',
    details: '系统数据成功恢复'
  },
  {
    id: 2,
    restoreTime: '2024-01-10 09:15:00',
    backupName: 'weekly_backup_20240107',
    status: 'success',
    statusText: '成功',
    details: '完整系统恢复'
  }
])

function createBackup() {
  isProcessing.value = true
  // 模拟备份创建
  setTimeout(() => {
    const newBackup = {
      id: backupList.value.length + 1,
      backupName: `${backupType.value === 'full' ? 'full' : 'incremental'}_backup_${new Date().toISOString().replace(/[:.]/g, '-')}`,
      backupType: backupType.value,
      backupTime: new Date().toLocaleString('zh-CN'),
      size: backupType.value === 'full' ? `${Math.floor(Math.random() * 100) + 100}.${Math.floor(Math.random() * 10)} GB` : `${Math.floor(Math.random() * 20) + 5}.${Math.floor(Math.random() * 10)} GB`,
      status: 'completed',
      statusText: '已完成'
    }
    backupList.value.unshift(newBackup)
    completedBackups.value = backupList.value.filter(b => b.status === 'completed')
    isProcessing.value = false
  }, 2000)
}

function restoreBackup(backup) {
  restoreForm.backupId = backup.id
  activeTab.value = '恢复操作'
}

function deleteBackup(backup) {
  // 模拟删除确认
  if (confirm(`确定要删除备份 ${backup.backupName} 吗？`)) {
    const index = backupList.value.findIndex(b => b.id === backup.id)
    if (index !== -1) {
      backupList.value.splice(index, 1)
      completedBackups.value = backupList.value.filter(b => b.status === 'completed')
    }
  }
}

function confirmRestore() {
  isProcessing.value = true
  // 模拟恢复操作
  setTimeout(() => {
    const selectedBackup = backupList.value.find(b => b.id === restoreForm.backupId)
    if (selectedBackup) {
      restoreHistory.value.unshift({
        id: restoreHistory.value.length + 1,
        restoreTime: new Date().toLocaleString('zh-CN'),
        backupName: selectedBackup.backupName,
        status: 'success',
        statusText: '成功',
        details: `使用${restoreForm.restoreMode}方式恢复数据${restoreForm.verifyData ? '并验证' : ''}`
      })
    }
    cancelRestore()
    isProcessing.value = false
  }, 3000)
}

function cancelRestore() {
  restoreForm.backupId = ''
  restoreForm.verifyData = true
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

.backup-restore {
  margin-top: 20px;
}

.backup-controls {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
}

.restore-section h4,
.restore-history h4 {
  color: #ffffff;
  margin-bottom: 16px;
  font-size: 16px;
}
</style>