<template>
  <div class="diagnosis-scope">
    <el-card shadow="hover" class="main-card">
      <template #header>
        <div class="card-header">
          <span>2.1.1 故障诊断范围</span>
        </div>
      </template>
      
      <!-- 故障类型选择 -->
      <el-tabs v-model="activeTab">
        <!-- 绝缘故障 -->
        <el-tab-pane label="绝缘故障" name="insulation">
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">绝缘老化</el-descriptions-item>
            <el-descriptions-item label="具体特征">油中 CO/CO₂含量升高、介损值超标</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">检测介损值，评估绝缘寿命，计划更换</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">绝缘击穿</el-descriptions-item>
            <el-descriptions-item label="具体特征">局部放电量突增、油中 H₂/C₂H₂含量骤升</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">紧急停运，排查击穿点，修复绝缘</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">受潮</el-descriptions-item>
            <el-descriptions-item label="具体特征">油中微水含量≥30ppm</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">进行真空脱气脱水处理，检测微水含量至合格</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
        
        <!-- 热故障 -->
        <el-tab-pane label="热故障" name="thermal">
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">低温过热（150~300℃）</el-descriptions-item>
            <el-descriptions-item label="具体特征">油中 CH₄、C₂H₆含量升高</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">检查接头紧固度，清理接触面氧化层</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">中温过热（300~700℃）</el-descriptions-item>
            <el-descriptions-item label="具体特征">油中 CH₄、C₂H₄含量升高</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">排查铁芯多点接地，修复接地故障</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">高温过热（≥700℃）</el-descriptions-item>
            <el-descriptions-item label="具体特征">油中 C₂H₂含量升高、绕组温度≥140℃</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">紧急停运，检查绕组是否短路，更换受损部件</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
        
        <!-- 机械故障 -->
        <el-tab-pane label="机械故障" name="mechanical">
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">绕组变形</el-descriptions-item>
            <el-descriptions-item label="具体特征">振动频率偏移 ±5%、频率响应曲线异常</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">进行频响法复测，评估变形程度，必要时吊罩检修</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">铁芯多点接地</el-descriptions-item>
            <el-descriptions-item label="具体特征">接地电流≥1A、铁芯温度≥100℃</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">查找接地点，消除接地（如垫绝缘纸板）</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">分接开关故障</el-descriptions-item>
            <el-descriptions-item label="具体特征">接触电阻增大≥20%、操作声纹异常</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">清洗触点，调整机械传动，复测接触电阻</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
        
        <!-- 外部故障 -->
        <el-tab-pane label="外部故障" name="external">
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">套管污闪</el-descriptions-item>
            <el-descriptions-item label="具体特征">表面温度分布不均、温差≥10℃</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">停电清洗套管表面，涂覆防污涂料</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">桩头过热</el-descriptions-item>
            <el-descriptions-item label="具体特征">桩头温度≥90℃</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">紧固螺栓，更换老化垫片，涂抹导电膏</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="故障类型">漏油</el-descriptions-item>
            <el-descriptions-item label="具体特征">油位下降速率≥1%/ 天、图像识别漏油痕迹</el-descriptions-item>
            <el-descriptions-item label="典型处理建议">查找漏油点，更换密封件，补充绝缘油至正常油位</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const activeTab = ref('insulation')
</script>

<style scoped>
.diagnosis-scope {
  padding: 12px;
}

.main-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
}

.el-descriptions {
  margin-bottom: 16px;
}
</style>