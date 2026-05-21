import api from './client'

export function fetchSamples() {
  return api.get('/api/samples')
}
