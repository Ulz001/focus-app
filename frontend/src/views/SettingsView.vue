<template>
  <div class="page">
    <div class="header">
      <h1>设置</h1>
      <span class="icon">⚙️</span>
    </div>

    <div class="settings-group">
      <h3>主题</h3>
      <div class="theme-selector">
        <div class="theme-option" :class="{ active: settings.theme === 'dark' }" @click="setTheme('dark')">
          <div class="theme-preview dark"></div>
          <span>深色</span>
        </div>
        <div class="theme-option" :class="{ active: settings.theme === 'light' }" @click="setTheme('light')">
          <div class="theme-preview light"></div>
          <span>浅色</span>
        </div>
      </div>
    </div>

    <div class="settings-group">
      <h3>番茄钟</h3>
      <div class="setting-item">
        <div class="setting-info">
          <div class="setting-name">专注时长</div>
          <div class="setting-desc">每次专注时间（分钟）</div>
        </div>
        <div class="setting-control">
          <button @click="adjustSetting('focus_duration_min', -5)">−</button>
          <span>{{ safeNum(settings.focus_duration_min) }}</span>
          <button @click="adjustSetting('focus_duration_min', 5)">+</button>
        </div>
      </div>
      <div class="setting-item">
        <div class="setting-info">
          <div class="setting-name">短休息</div>
          <div class="setting-desc">短休息时长（分钟）</div>
        </div>
        <div class="setting-control">
          <button @click="adjustSetting('short_break_min', -1)">−</button>
          <span>{{ safeNum(settings.short_break_min) }}</span>
          <button @click="adjustSetting('short_break_min', 1)">+</button>
        </div>
      </div>
      <div class="setting-item">
        <div class="setting-info">
          <div class="setting-name">长休息</div>
          <div class="setting-desc">长休息时长（分钟）</div>
        </div>
        <div class="setting-control">
          <button @click="adjustSetting('long_break_min', -5)">−</button>
          <span>{{ safeNum(settings.long_break_min) }}</span>
          <button @click="adjustSetting('long_break_min', 5)">+</button>
        </div>
      </div>
    </div>

    <div class="settings-group">
      <h3>提醒</h3>
      <div class="setting-item">
        <div class="setting-info">
          <div class="setting-name">通知提醒</div>
          <div class="setting-desc">任务到期时发送通知</div>
        </div>
        <div class="toggle" :class="{ on: settings.sound_enabled }" @click="toggleSetting('sound_enabled')">
          <div class="toggle-dot"></div>
        </div>
      </div>
      <div class="setting-item">
        <div class="setting-info">
          <div class="setting-name">震动提醒</div>
          <div class="setting-desc">提醒时震动</div>
        </div>
        <div class="toggle" :class="{ on: settings.vibrate_enabled }" @click="toggleSetting('vibrate_enabled')">
          <div class="toggle-dot"></div>
        </div>
      </div>
      <div class="setting-item">
        <div class="setting-info">
          <div class="setting-name">最大提醒次数</div>
          <div class="setting-desc">任务未响应时最多提醒几次</div>
        </div>
        <div class="setting-control">
          <button @click="adjustSetting('notification_count', -1)">−</button>
          <span>{{ safeNum(settings.notification_count) }}</span>
          <button @click="adjustSetting('notification_count', 1)">+</button>
        </div>
      </div>
    </div>

    <div class="settings-group">
      <h3>其他</h3>
      <div class="setting-item" @click="inheritTasks">
        <div class="setting-info">
          <div class="setting-name">继承昨日任务</div>
          <div class="setting-desc">将昨日未完成的任务自动继承到今天</div>
        </div>
        <span class="arrow">›</span>
      </div>
    </div>

    <div class="version">醒着 v1.0.0 · by 何雪毅</div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useSettingsStore } from '../stores/settings'
import { useTaskStore } from '../stores/task'
import { showToast } from 'vant'

const settingsStore = useSettingsStore()
const taskStore = useTaskStore()
const settings = ref({
  theme: 'dark',
  focus_duration_min: 25,
  short_break_min: 5,
  long_break_min: 15,
  max_daily_tasks: 5,
  notification_count: 3,
  sound_enabled: true,
  vibrate_enabled: true,
})

onMounted(async () => {
  await settingsStore.load()
  settings.value = { ...settings.value, ...settingsStore.settings }
})

function safeNum(val) {
  const n = parseInt(val)
  return isNaN(n) ? 25 : n
}

async function setTheme(theme) {
  settings.value.theme = theme
  try {
    await settingsStore.save({ theme })
    showToast('主题已切换')
  } catch (e) {
    showToast('切换失败')
  }
}

async function toggleSetting(key) {
  settings.value[key] = !settings.value[key]
  try {
    await settingsStore.save({ [key]: settings.value[key] })
  } catch (e) {
    showToast('保存失败')
  }
}

async function adjustSetting(key, delta) {
  const current = safeNum(settings.value[key])
  const newVal = Math.max(1, current + delta)
  settings.value[key] = newVal
  try {
    await settingsStore.save({ [key]: newVal })
  } catch (e) {
    showToast('保存失败')
  }
}

async function inheritTasks() {
  try {
    const result = await taskStore.doInherit()
    showToast(`已继承 ${result.inherited_count} 个任务`)
  } catch (e) {
    showToast('继承失败')
  }
}
</script>

<style scoped>
.page { padding: 16px; padding-bottom: 80px; }
.header { display: flex; justify-content: space-between; align-items: center; padding: 12px 0; }
.header h1 { font-size: 24px; font-weight: 600; color: var(--accent); }
.header .icon { font-size: 22px; }
.settings-group { background: var(--bg-secondary); border-radius: 12px; padding: 16px; margin-bottom: 16px; border: 1px solid var(--border-color); }
.settings-group h3 { font-size: 12px; color: var(--text-secondary); margin-bottom: 12px; text-transform: uppercase; letter-spacing: 0.5px; }
.theme-selector { display: flex; gap: 12px; }
.theme-option {
  flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px;
  padding: 12px; border-radius: 10px; border: 2px solid transparent; cursor: pointer;
  transition: all 0.2s;
}
.theme-option.active { border-color: var(--accent); }
.theme-preview { width: 48px; height: 32px; border-radius: 6px; }
.theme-preview.dark { background: #0f1117; border: 1px solid #27272a; }
.theme-preview.light { background: #f5f5f5; border: 1px solid #ddd; }
.theme-option span { font-size: 13px; color: var(--text-primary); }
.setting-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 0; border-bottom: 1px solid var(--border-color);
}
.setting-item:last-child { border-bottom: none; }
.setting-info { flex: 1; }
.setting-name { font-size: 15px; margin-bottom: 2px; color: var(--text-primary); }
.setting-desc { font-size: 12px; color: var(--text-secondary); }
.setting-control { display: flex; align-items: center; gap: 12px; }
.setting-control button {
  width: 28px; height: 28px; border-radius: 6px; border: none;
  background: var(--bg-tertiary); color: var(--text-primary); font-size: 16px; cursor: pointer;
}
.setting-control span { font-size: 15px; min-width: 24px; text-align: center; color: var(--text-primary); }
.toggle {
  width: 44px; height: 24px; background: var(--bg-tertiary); border-radius: 12px;
  position: relative; cursor: pointer; transition: background 0.2s;
}
.toggle.on { background: var(--accent); }
.toggle-dot {
  width: 20px; height: 20px; background: white; border-radius: 50%;
  position: absolute; top: 2px; left: 2px; transition: left 0.2s;
}
.toggle.on .toggle-dot { left: 22px; }
.arrow { color: var(--text-secondary); font-size: 18px; }
.version { text-align: center; font-size: 12px; color: var(--text-secondary); padding: 20px 0; }
</style>
