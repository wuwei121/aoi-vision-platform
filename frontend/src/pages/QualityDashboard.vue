<template>
  <section class="page-section">
    <div class="toolbar">
      <el-button @click="loadDashboard">刷新看板</el-button>
    </div>

    <div class="metric-grid">
      <el-card v-for="metric in metrics" :key="metric.label" shadow="never">
        <div class="metric-label">{{ metric.label }}</div>
        <div class="metric-value">{{ metric.value }}</div>
      </el-card>
    </div>

    <div class="dashboard-grid">
      <div ref="resultChartRef" class="chart"></div>
      <div ref="defectChartRef" class="chart"></div>
    </div>

    <el-table :data="recentRecords" border>
      <el-table-column prop="image_name" label="最近检测图像" min-width="160" />
      <el-table-column prop="recipe_name" label="配方" min-width="150" />
      <el-table-column prop="result" label="结果" width="90">
        <template #default="{ row }">
          <el-tag :type="row.result === 'OK' ? 'success' : 'danger'">
            {{ row.result }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="defect_count" label="缺陷数" width="90" />
      <el-table-column prop="outer_diameter" label="外径(mm)" width="110" />
      <el-table-column prop="inner_diameter" label="内径(mm)" width="110" />
      <el-table-column prop="created_at" label="时间" min-width="180" />
    </el-table>
  </section>
</template>

<script setup>
import * as echarts from 'echarts'
import { computed, nextTick, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { fetchDashboardCharts, fetchDashboardSummary } from '../api/dashboard'

const resultChartRef = ref(null)
const defectChartRef = ref(null)
const recentRecords = ref([])
const summary = ref({
  total: 0,
  ok_count: 0,
  ng_count: 0,
  pass_rate: 0,
  avg_processing_time: 0
})
let resultChart = null
let defectChart = null

const metrics = computed(() => [
  { label: '总检测数', value: summary.value.total },
  { label: 'OK 数量', value: summary.value.ok_count },
  { label: 'NG 数量', value: summary.value.ng_count },
  { label: '合格率', value: `${summary.value.pass_rate}%` },
  { label: '平均耗时', value: `${summary.value.avg_processing_time} ms` }
])

async function loadDashboard() {
  try {
    const [summaryResponse, chartsResponse] = await Promise.all([
      fetchDashboardSummary(),
      fetchDashboardCharts()
    ])
    summary.value = summaryResponse.data
    recentRecords.value = chartsResponse.data.recent_records || []
    await nextTick()
    renderResultChart(chartsResponse.data.ok_ng || [])
    renderDefectChart(chartsResponse.data.defect_distribution || [])
  } catch (error) {
    ElMessage.error('质量看板数据加载失败')
  }
}

function renderResultChart(data) {
  if (!resultChart) {
    resultChart = echarts.init(resultChartRef.value)
  }
  const coloredData = data.map((item) => ({
    ...item,
    itemStyle: {
      color: item.name === 'OK' ? '#16a34a' : '#ef4444'
    }
  }))
  resultChart.setOption({
    title: { text: 'OK / NG 比例', left: 'center' },
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [
      {
        name: '检测结果',
        type: 'pie',
        radius: ['42%', '68%'],
        data: coloredData
      }
    ]
  })
}

function renderDefectChart(data) {
  if (!defectChart) {
    defectChart = echarts.init(defectChartRef.value)
  }
  defectChart.setOption({
    title: { text: '缺陷数量分布', left: 'center' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: data.map((item) => item.name) },
    yAxis: { type: 'value' },
    series: [
      {
        name: '记录数',
        type: 'bar',
        data: data.map((item) => item.value),
        itemStyle: { color: '#2563eb' }
      }
    ]
  })
}

onMounted(loadDashboard)
</script>
