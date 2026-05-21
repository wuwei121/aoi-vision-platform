import api from './client'

export function fetchRecords(params = {}) {
  return api.get('/api/records', { params })
}

export function fetchRecord(id) {
  return api.get(`/api/records/${id}`)
}

export function deleteRecord(id) {
  return api.delete(`/api/records/${id}`)
}

export function exportRecords(params = {}) {
  return api.get('/api/records/export', {
    params,
    responseType: 'blob'
  })
}
