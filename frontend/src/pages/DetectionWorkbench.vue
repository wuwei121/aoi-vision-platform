<template>
  <section class="page-section">
    <div class="toolbar">
      <el-select
        v-model="selectedRecipeId"
        filterable
        placeholder="请选择检测配方"
        style="width: 280px"
      >
        <el-option
          v-for="recipe in recipes"
          :key="recipe.id"
          :label="recipe.name"
          :value="recipe.id"
        />
      </el-select>

      <el-upload
        :auto-upload="false"
        :show-file-list="false"
        accept=".bmp,.jpg,.jpeg,.png,.tif,.tiff"
        :on-change="handleFileChange"
      >
        <el-button>选择图片</el-button>
      </el-upload>

      <el-button type="primary" :loading="detecting" @click="startDetection">
        开始检测
      </el-button>
      <el-text truncated>{{ selectedFile?.name || '未选择图片' }}</el-text>
    </div>

    <el-alert
      title="请选择检测配方并上传图片，系统将输出原图、结果图、缺陷统计、尺寸测量和判定原因。"
      description="检测流程包含图像预处理、缺陷定位、面积统计和尺寸测量，并按配方阈值生成 OK/NG 判定。"
      type="info"
      show-icon
      :closable="false"
      class="workbench-alert"
    />

    <el-row :gutter="16">
      <el-col :span="16">
        <div class="image-compare">
          <div class="image-panel">
            <div class="image-title">原图</div>
            <img v-if="detectionResult?.original_image_url" :src="detectionResult.original_image_url" alt="原图" />
            <div v-else class="vision-canvas">等待上传图片</div>
          </div>
          <div class="image-panel">
            <div class="image-title">结果图</div>
            <img v-if="detectionResult?.result_image_url" :src="detectionResult.result_image_url" alt="结果图" />
            <div v-else class="vision-canvas">等待检测结果</div>
          </div>
        </div>
      </el-col>

      <el-col :span="8">
        <el-card shadow="never" class="result-card">
          <template #header>
            <div class="card-header">
              <span>检测结果</span>
              <el-tag v-if="detectionResult" :type="detectionResult.result === 'OK' ? 'success' : 'danger'">
                {{ detectionResult.result }}
              </el-tag>
              <el-tag v-else type="info">待检测</el-tag>
            </div>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="配方">
              {{ selectedRecipe?.name || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="缺陷数量">
              {{ detectionResult?.defect_count ?? '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="最大缺陷面积">
              {{ formatArea(detectionResult?.max_defect_area) }}
            </el-descriptions-item>
            <el-descriptions-item label="缺陷总面积">
              {{ formatArea(detectionResult?.total_defect_area) }}
            </el-descriptions-item>
            <el-descriptions-item label="外径">
              {{ formatMeasurement(detectionResult?.outer_diameter) }}
            </el-descriptions-item>
            <el-descriptions-item label="内径">
              {{ formatMeasurement(detectionResult?.inner_diameter) }}
            </el-descriptions-item>
            <el-descriptions-item label="圆心偏移">
              {{ formatMeasurement(detectionResult?.center_offset) }}
            </el-descriptions-item>
            <el-descriptions-item label="检测耗时">
              {{ detectionResult ? `${detectionResult.processing_time} ms` : '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="判定原因">
              {{ detectionResult?.reason || '-' }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <el-table
      class="defect-table"
      :data="detectionResult?.defect_boxes || []"
      border
      empty-text="暂无缺陷明细"
    >
      <el-table-column prop="index" label="#" width="70" />
      <el-table-column prop="x" label="X" width="90" />
      <el-table-column prop="y" label="Y" width="90" />
      <el-table-column prop="width" label="宽" width="90" />
      <el-table-column prop="height" label="高" width="90" />
      <el-table-column prop="area" label="面积(mm²)" width="130" />
      <el-table-column prop="area_px" label="面积(px)" width="120" />
    </el-table>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { detectImage } from '../api/detect'
import { fetchRecipes } from '../api/recipes'

const recipes = ref([])
const selectedRecipeId = ref(null)
const selectedFile = ref(null)
const detecting = ref(false)
const detectionResult = ref(null)

const selectedRecipe = computed(() => {
  return recipes.value.find((recipe) => recipe.id === selectedRecipeId.value)
})

async function loadRecipes() {
  try {
    const response = await fetchRecipes()
    recipes.value = response.data.items || []
    selectedRecipeId.value = recipes.value[0]?.id || null
  } catch (error) {
    ElMessage.error('配方列表加载失败')
  }
}

function handleFileChange(uploadFile) {
  selectedFile.value = uploadFile.raw
  detectionResult.value = null
}

async function startDetection() {
  if (!selectedRecipeId.value) {
    ElMessage.warning('请先选择检测配方')
    return
  }
  if (!selectedFile.value) {
    ElMessage.warning('请先选择图片')
    return
  }

  const formData = new FormData()
  formData.append('recipe_id', selectedRecipeId.value)
  formData.append('image', selectedFile.value)

  detecting.value = true
  try {
    const response = await detectImage(formData)
    detectionResult.value = response.data
    ElMessage.success('检测完成')
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '检测失败')
  } finally {
    detecting.value = false
  }
}

function formatMeasurement(value) {
  return value === null || value === undefined ? '-' : `${value} mm`
}

function formatArea(value) {
  return value === null || value === undefined ? '-' : `${value} mm²`
}

onMounted(loadRecipes)
</script>
