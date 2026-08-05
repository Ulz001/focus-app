import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getSettings as fetchSettings, updateSettings as updateSettingsApi } from '../services/api'

export const useSettingsStore = defineStore('settings', () => {
  const settings = ref({
    theme: 'dark',
    focus_duration_min: 25,
    short_break_min: 5,
    long_break_min: 15,
    max_daily_tasks: 5,
    notification_count: 3,
    sound_enabled: true,
    vibrate_enabled: true,
    dnd_start: '23:00',
    dnd_end: '07:00',
  })
  const loading = ref(false)

  async function load() {
    loading.value = true
    try {
      const data = await fetchSettings()
      if (data && typeof data === 'object') {
        settings.value = { ...settings.value, ...data }
      }
    } catch (e) {
      console.error('Failed to load settings', e)
    } finally {
      loading.value = false
    }
  }

  async function save(updates) {
    try {
      const updated = await updateSettingsApi(updates)
      if (updated && typeof updated === 'object') {
        settings.value = { ...settings.value, ...updated }
      }
    } catch (e) {
      console.error('Failed to save settings', e)
    }
  }

  return { settings, loading, load, save }
})
