<template>
  <section class="page-section simulation-page">
    <el-steps :active="activeStep" finish-status="success" align-center>
      <el-step title="上料" />
      <el-step title="触发拍照" />
      <el-step title="视觉检测" />
      <el-step title="分拣判定" />
    </el-steps>

    <div class="toolbar simulation-toolbar">
      <el-button type="primary" :disabled="running" @click="startSimulation">开始模拟</el-button>
      <el-button :disabled="!running" @click="pauseSimulation">暂停模拟</el-button>
      <el-button @click="resetStats">重置统计</el-button>
      <el-tag :type="running ? 'success' : 'info'" effect="plain">
        {{ running ? '模拟运行中' : '模拟已暂停' }}
      </el-tag>
    </div>

    <el-alert
      title="系统按固定节拍循环检测样例图，实时统计 OK/NG 数量、合格率和最近检测结果。"
      description="每次检测都会调用后端视觉检测接口，并将检测结果写入记录，用于质量追溯和看板统计。"
      type="info"
      show-icon
      :closable="false"
      class="workbench-alert"
    />

    <div class="metric-grid">
      <el-card v-for="metric in metrics" :key="metric.label" shadow="never">
        <div class="metric-label">{{ metric.label }}</div>
        <div class="metric-value">{{ metric.value }}</div>
      </el-card>
    </div>

    <el-row :gutter="16">
      <el-col :span="16">
        <div class="image-compare simulation-compare">
          <div class="image-panel">
            <div class="image-title">当前样例图</div>
            <img v-if="currentSample?.image_path" :src="currentSample.image_path" :alt="currentSample.name" />
            <div v-else class="vision-canvas">等待开始模拟</div>
          </div>
          <div class="image-panel">
            <div class="image-title">检测结果图</div>
            <img v-if="currentResult?.result_image_url" :src="currentResult.result_image_url" alt="检测结果图" />
            <div v-else class="vision-canvas">等待检测结果</div>
          </div>
        </div>
      </el-col>

      <el-col :span="8">
        <el-card shadow="never" class="result-card">
          <template #header>
            <div class="card-header">
              <span>分拣判定</span>
              <el-tag v-if="currentResult" :type="currentResult.result === 'OK' ? 'success' : 'danger'">
                {{ currentResult.result }}
              </el-tag>
              <el-tag v-else type="info">待检测</el-tag>
            </div>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="样例">
              {{ currentSample?.name || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="配方">
              {{ currentResult?.recipe_name || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="缺陷数">
              {{ currentResult?.defect_count ?? '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="外径">
              {{ formatMeasurement(currentResult?.outer_diameter) }}
            </el-descriptions-item>
            <el-descriptions-item label="内径">
              {{ formatMeasurement(currentResult?.inner_diameter) }}
            </el-descriptions-item>
            <el-descriptions-item label="圆心偏移">
              {{ formatMeasurement(currentResult?.center_offset) }}
            </el-descriptions-item>
            <el-descriptions-item label="判定原因">
              {{ currentResult?.reason || '-' }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <div class="placeholder-grid sample-strip">
      <el-card v-for="sample in samples" :key="sample.id" shadow="never" class="sample-card">
        <img class="sample-image" :src="sample.image_path" :alt="sample.name" />
        <h3>{{ sample.name }}</h3>
        <p>产品类型：{{ sample.product_type }}</p>
        <p>样例标签：{{ sample.label }}</p>
      </el-card>
    </div>
  </section>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { detectImage } from '../api/detect'
import { fetchRecipes } from '../api/recipes'
import { fetchSamples } from '../api/samples'

const samples = ref([])
const recipes = ref([])
const running = ref(false)
const detecting = ref(false)
const timer = ref(null)
const sampleIndex = ref(0)
const currentSample = ref(null)
const currentResult = ref(null)
const stats = ref({
  total: 0,
  ok: 0,
  ng: 0
})

const metrics = computed(() => [
  { label: '总检测数', value: stats.value.total },
  { label: 'OK 数量', value: stats.value.ok },
  { label: 'NG 数量', value: stats.value.ng },
  { label: '合格率', value: `${passRate.value}%` }
])

const passRate = computed(() => {
  return stats.value.total ? ((stats.value.ok / stats.value.total) * 100).toFixed(1) : '0.0'
})

const activeStep = computed(() => {
  if (!currentResult.value) return running.value ? 2 : 0
  return currentResult.value.result === 'OK' ? 4 : 3
})

async function loadInitialData() {
  try {
    const [recipeResponse, sampleResponse] = await Promise.all([
      fetchRecipes(),
      fetchSamples()
    ])
    recipes.value = recipeResponse.data.items || []
    samples.value = sampleResponse.data.items || []
  } catch (error) {
    ElMessage.error('产线模拟数据加载失败')
  }
}

function startSimulation() {
  if (!samples.value.length || !recipes.value.length) {
    ElMessage.warning('样例或配方数据未加载完成')
    return
  }
  running.value = true
  runOneCycle()
  timer.value = window.setInterval(runOneCycle, 1000)
}

function pauseSimulation() {
  running.value = false
  if (timer.value) {
    window.clearInterval(timer.value)
    timer.value = null
  }
}

function resetStats() {
  pauseSimulation()
  stats.value = { total: 0, ok: 0, ng: 0 }
  currentResult.value = null
  currentSample.value = null
  sampleIndex.value = 0
}

async function runOneCycle() {
  if (detecting.value || !samples.value.length) return

  detecting.value = true
  const sample = samples.value[sampleIndex.value % samples.value.length]
  sampleIndex.value += 1
  currentSample.value = sample

  try {
    const recipe = findRecipeForSample(sample)
    if (!recipe) {
      throw new Error(`未找到产品类型 ${sample.product_type} 对应配方`)
    }
    const blob = await fetch(sample.image_path).then((response) => response.blob())
    const filename = sample.image_path.split('/').pop() || `${sample.name}.png`
    const file = new File([blob], filename, { type: blob.type || 'image/png' })
    const formData = new FormData()
    formData.append('recipe_id', recipe.id)
    formData.append('image', file)
    const response = await detectImage(formData)
    currentResult.value = response.data
    stats.value.total += 1
    if (response.data.result === 'OK') {
      stats.value.ok += 1
    } else {
      stats.value.ng += 1
    }
  } catch (error) {
    ElMessage.error(error.message || '模拟检测失败')
    pauseSimulation()
  } finally {
    detecting.value = false
  }
}

function findRecipeForSample(sample) {
  return recipes.value.find((recipe) => recipe.product_type === sample.product_type) || recipes.value[0]
}

function formatMeasurement(value) {
  return value === null || value === undefined ? '-' : `${value} mm`
}

onMounted(loadInitialData)
onBeforeUnmount(pauseSimulation)
</script>
