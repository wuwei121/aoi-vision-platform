import api from './client'

export function fetchDashboardSummary() {
  return api.get('/api/dashboard/summary')
}

export function fetchDashboardCharts() {
  return api.get('/api/dashboard/charts')
}
