import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// 任务
export const getTasks = (params = '') => api.get(`/tasks${params}`).then(r => r.data)
export const createTask = (data) => api.post('/tasks', data).then(r => r.data)
export const updateTask = (id, data) => api.put(`/tasks/${id}`, data).then(r => r.data)
export const deleteTask = (id) => api.delete(`/tasks/${id}`).then(r => r.data)
export const getDailyStats = (date = null) => {
  const params = date ? `?date_str=${date}` : ''
  return api.get(`/tasks/stats/daily${params}`).then(r => r.data)
}
export const getHistory = (days = 7) => api.get(`/tasks/history?days=${days}`).then(r => r.data)
export const inheritTasks = () => api.post('/tasks/inherit-today').then(r => r.data)

// 番茄钟
export const startPomodoro = (data) => api.post('/pomodoro/start', data).then(r => r.data)
export const completePomodoro = (id) => api.post(`/pomodoro/${id}/complete`).then(r => r.data)
export const getSessions = (days = 7) => api.get(`/pomodoro/sessions?days=${days}`).then(r => r.data)
export const getDailyPomoStats = (date = null) => {
  const params = date ? `?date_str=${date}` : ''
  return api.get(`/pomodoro/stats/daily${params}`).then(r => r.data)
}

// 设置
export const getSettings = () => api.get('/settings').then(r => r.data)
export const updateSettings = (data) => api.put('/settings', data).then(r => r.data)
