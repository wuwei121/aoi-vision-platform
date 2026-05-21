import api from './client'

export function fetchRecipes() {
  return api.get('/api/recipes')
}

export function createRecipe(data) {
  return api.post('/api/recipes', data)
}

export function updateRecipe(id, data) {
  return api.put(`/api/recipes/${id}`, data)
}

export function deleteRecipe(id) {
  return api.delete(`/api/recipes/${id}`)
}
