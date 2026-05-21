<template>
  <section class="page-section records-page">
    <div class="toolbar">
      <el-select v-model="resultFilter" clearable placeholder="按结果筛选" style="width: 160px">
        <el-option label="OK" value="OK" />
        <el-option label="NG" value="NG" />
      </el-select>
      <el-button @click="loadRecords">查询</el-button>
      <el-button type="primary" @click="downloadExport">导出 CSV</el-button>
    </div>

    <el-table :data="records" border v-loading="loading" class="compact-table records-table">
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="image_name" label="图像名称" min-width="150" />
      <el-table-column prop="recipe_name" label="配方" min-width="150" />
      <el-table-column prop="result" label="结果" width="90">
        <template #default="{ row }">
          <el-tag :type="row.result === 'OK' ? 'success' : 'danger'">
            {{ row.result }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="defect_count" label="缺陷数" width="90" />
      <el-table-column prop="max_defect_area" label="最大缺陷面积" width="130" />
      <el-table-column prop="total_defect_area" label="缺陷总面积" width="120" />
      <el-table-column prop="outer_diameter" label="外径(mm)" width="110" />
      <el-table-column prop="inner_diameter" label="内径(mm)" width="110" />
      <el-table-column prop="center_offset" label="圆心偏移(mm)" width="130" />
      <el-table-column prop="processing_time" label="耗时(ms)" width="100" />
      <el-table-column prop="reason" label="判定原因" min-width="220" />
      <el-table-column label="图像" width="150" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="openImageDialog(row)">查看</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="imageDialogVisible" title="检测图像" width="960px">
      <div class="image-compare">
        <div class="image-panel">
          <div class="image-title">原图</div>
          <img v-if="selectedRecord?.original_image_path" :src="selectedRecord.original_image_path" alt="原图" />
        </div>
        <div class="image-panel">
          <div class="image-title">结果图</div>
          <img v-if="selectedRecord?.result_image_path" :src="selectedRecord.result_image_path" alt="结果图" />
        </div>
      </div>
    </el-dialog>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { exportRecords, fetchRecords } from '../api/records'

const records = ref([])
const resultFilter = ref('')
const loading = ref(false)
const imageDialogVisible = ref(false)
const selectedRecord = ref(null)

async function loadRecords() {
  loading.value = true
  try {
    const params = resultFilter.value ? { result: resultFilter.value } : {}
    const response = await fetchRecords(params)
    records.value = response.data.items || []
  } catch (error) {
    ElMessage.error('检测记录加载失败')
  } finally {
    loading.value = false
  }
}

async function downloadExport() {
  try {
    const params = resultFilter.value ? { result: resultFilter.value } : {}
    const response = await exportRecords(params)
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = 'aoi_detection_records.csv'
    link.click()
    window.URL.revokeObjectURL(url)
  } catch (error) {
    ElMessage.error('记录导出失败')
  }
}

function openImageDialog(row) {
  selectedRecord.value = row
  imageDialogVisible.value = true
}

onMounted(loadRecords)
</script>
