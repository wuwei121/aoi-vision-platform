<template>
  <el-container class="app-shell">
    <el-aside class="sidebar" width="224px">
      <div class="brand">
        <div class="brand-mark">AOI</div>
        <div>
          <div class="brand-title">视觉检测平台</div>
          <div class="brand-subtitle">Industrial QA</div>
        </div>
      </div>

      <el-menu
        class="nav-menu"
        :default-active="activePage"
        @select="activePage = $event"
      >
        <el-menu-item
          v-for="page in pages"
          :key="page.key"
          :index="page.key"
        >
          <span>{{ page.label }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="topbar">
        <div>
          <h1>{{ currentPage.label }}</h1>
          <p>{{ currentPage.description }}</p>
        </div>
        <el-tag :type="healthState.type" effect="dark">
          {{ healthState.label }}
        </el-tag>
      </el-header>

      <el-main class="main-panel">
        <component :is="currentPage.component" />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

import DetectionWorkbench from './pages/DetectionWorkbench.vue'
import LineSimulation from './pages/LineSimulation.vue'
import RecipeManagement from './pages/RecipeManagement.vue'
import InspectionRecords from './pages/InspectionRecords.vue'
import QualityDashboard from './pages/QualityDashboard.vue'
import { getHealth } from './api/health'

const activePage = ref('workbench')
const healthState = ref({
  type: 'info',
  label: '后端连接检测中'
})

const pages = [
  {
    key: 'workbench',
    label: '检测工作台',
    description: '上传样例图，执行 OpenCV 缺陷定位、尺寸测量和 OK/NG 判定。',
    component: DetectionWorkbench
  },
  {
    key: 'line',
    label: '产线模拟',
    description: '按固定节拍循环检测样例图，模拟产线质检与分拣统计。',
    component: LineSimulation
  },
  {
    key: 'recipes',
    label: '配方管理',
    description: '维护产品型号、缺陷阈值、尺寸阈值和检测灵敏度。',
    component: RecipeManagement
  },
  {
    key: 'records',
    label: '检测记录',
    description: '查看历史检测结果、尺寸测量、缺陷统计和判定原因。',
    component: InspectionRecords
  },
  {
    key: 'dashboard',
    label: '质量看板',
    description: '展示检测总量、OK/NG 数量、合格率和耗时统计。',
    component: QualityDashboard
  }
]

const currentPage = computed(() => {
  return pages.find((page) => page.key === activePage.value) || pages[0]
})

onMounted(async () => {
  try {
    const response = await getHealth()
    healthState.value = {
      type: 'success',
      label: `${response.data.status.toUpperCase()} · 后端已连接`
    }
  } catch (error) {
    healthState.value = {
      type: 'danger',
      label: '后端未连接'
    }
  }
})
</script>
