import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getTasks, createTask, updateTask, deleteTask, getDailyStats, getHistory, inheritTasks } from '../services/api'
import { getSettings, updateSettings } from '../services/api'

export const useTaskStore = defineStore('task', () => {
  const tasks = ref([])
  const dailyStats = ref(null)
  const history = ref([])
  const loading = ref(false)

  async function loadTasks(date = null) {
    loading.value = true
    try {
      const params = date ? `?due_date=${date}` : ''
      tasks.value = await getTasks(params)
    } finally {
      loading.value = false
    }
  }

  async function loadStats(date = null) {
    try {
      dailyStats.value = await getDailyStats(date)
    } catch (e) {
      console.error('Failed to load stats', e)
    }
  }

  async function loadHistory(days = 7) {
    try {
      history.value = await getHistory(days)
    } catch (e) {
      console.error('Failed to load history', e)
    }
  }

  async function addTask(taskData) {
    const task = await createTask(taskData)
    tasks.value.unshift(task)
    return task
  }

  async function toggleTask(taskId) {
    const task = tasks.value.find(t => t.id === taskId)
    if (!task) return
    const newStatus = task.status === 'completed' ? 'pending' : 'completed'
    await updateTask(taskId, { status: newStatus })
    if (task) task.status = newStatus
  }

  async function removeTask(taskId) {
    await deleteTask(taskId)
    tasks.value = tasks.value.filter(t => t.id !== taskId)
  }

  async function doInherit() {
    return await inheritTasks()
  }

  return {
    tasks, dailyStats, history, loading,
    loadTasks, loadStats, loadHistory,
    addTask, toggleTask, removeTask, doInherit,
  }
})
