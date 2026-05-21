<template>
  <section class="page-section">
    <div class="toolbar">
      <el-button type="primary" @click="openCreateDialog">新增配方</el-button>
    </div>

    <div class="page-hint recipe-hint">
      检测配方用于配置不同产品类型的缺陷阈值、尺寸阈值和检测灵敏度，检测时会按所选配方输出 OK/NG 判定。
    </div>

    <el-table :data="recipes" border v-loading="loading" class="compact-table">
      <el-table-column prop="name" label="配方名称" min-width="170" />
      <el-table-column prop="product_type" label="产品类型" min-width="130" />
      <el-table-column prop="max_defect_count" label="最大缺陷数" width="110" />
      <el-table-column prop="max_single_defect_area" label="单缺陷面积" width="120" />
      <el-table-column prop="max_total_defect_area" label="总缺陷面积" width="120" />
      <el-table-column prop="pixel_per_mm" label="像素/mm" width="100" />
      <el-table-column prop="sensitivity" label="灵敏度" width="90" />
      <el-table-column label="操作" width="160" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="openEditDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="removeRecipe(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="720px">
      <el-form :model="form" label-width="150px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="配方名称">
              <el-input v-model="form.name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="产品类型">
              <el-input v-model="form.product_type" />
            </el-form-item>
          </el-col>
          <el-col :span="12" v-for="field in numericFields" :key="field.key">
            <el-form-item :label="field.label">
              <el-input-number
                v-model="form[field.key]"
                :min="field.min"
                :step="field.step"
                controls-position="right"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRecipe">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import {
  createRecipe,
  deleteRecipe,
  fetchRecipes,
  updateRecipe
} from '../api/recipes'

const recipes = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const editingId = ref(null)

const defaultForm = {
  name: '',
  product_type: '',
  max_defect_count: 0,
  max_single_defect_area: 0,
  max_total_defect_area: 0,
  outer_diameter_min: null,
  outer_diameter_max: null,
  inner_diameter_min: null,
  inner_diameter_max: null,
  pixel_per_mm: 1,
  sensitivity: 0.5
}

const form = reactive({ ...defaultForm })

const numericFields = [
  { key: 'max_defect_count', label: '最大缺陷数', min: 0, step: 1 },
  { key: 'max_single_defect_area', label: '单个缺陷最大面积', min: 0, step: 0.1 },
  { key: 'max_total_defect_area', label: '缺陷总面积阈值', min: 0, step: 0.1 },
  { key: 'outer_diameter_min', label: '外径下限', min: 0, step: 0.01 },
  { key: 'outer_diameter_max', label: '外径上限', min: 0, step: 0.01 },
  { key: 'inner_diameter_min', label: '内径下限', min: 0, step: 0.01 },
  { key: 'inner_diameter_max', label: '内径上限', min: 0, step: 0.01 },
  { key: 'pixel_per_mm', label: '像素/mm', min: 0, step: 0.1 },
  { key: 'sensitivity', label: '灵敏度', min: 0, step: 0.01 }
]

const dialogTitle = computed(() => (editingId.value ? '编辑配方' : '新增配方'))

function resetForm() {
  Object.assign(form, defaultForm)
}

async function loadRecipes() {
  loading.value = true
  try {
    const response = await fetchRecipes()
    recipes.value = response.data.items || []
  } catch (error) {
    ElMessage.error('配方列表加载失败')
  } finally {
    loading.value = false
  }
}

function openCreateDialog() {
  editingId.value = null
  resetForm()
  dialogVisible.value = true
}

function openEditDialog(row) {
  editingId.value = row.id
  Object.assign(form, defaultForm, row)
  dialogVisible.value = true
}

async function submitRecipe() {
  try {
    if (editingId.value) {
      await updateRecipe(editingId.value, form)
      ElMessage.success('配方已更新')
    } else {
      await createRecipe(form)
      ElMessage.success('配方已创建')
    }
    dialogVisible.value = false
    await loadRecipes()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '配方保存失败')
  }
}

async function removeRecipe(row) {
  try {
    await ElMessageBox.confirm(`确认删除配方「${row.name}」？`, '删除确认', {
      type: 'warning'
    })
    await deleteRecipe(row.id)
    ElMessage.success('配方已删除')
    await loadRecipes()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('配方删除失败')
    }
  }
}

onMounted(loadRecipes)
</script>
