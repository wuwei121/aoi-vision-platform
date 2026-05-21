import api from './client'

export function detectImage(formData) {
  return api.post('/api/detect', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
