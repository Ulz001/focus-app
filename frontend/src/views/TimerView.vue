<template>
  <div class="page">
    <div class="header">
      <h1>番茄钟</h1>
      <span class="icon">🍅</span>
    </div>

    <div class="mode-tabs">
      <span :class="{ active: mode === 'focus' }" @click="switchMode('focus')">专注</span>
      <span :class="{ active: mode === 'shortBreak' }" @click="switchMode('shortBreak')">短休息</span>
      <span :class="{ active: mode === 'longBreak' }" @click="switchMode('longBreak')">长休息</span>
    </div>

    <div class="timer-section">
      <div class="timer-circle" :class="{ running: isRunning, paused: isPaused }">
        <div class="timer-ring">
          <svg viewBox="0 0 200 200">
            <circle cx="100" cy="100" r="90" fill="none" stroke="var(--border-color)" stroke-width="4"/>
            <circle
              cx="100" cy="100" r="90" fill="none" stroke="var(--accent)" stroke-width="4"
              :stroke-dasharray="`${progress} 565`"
              stroke-linecap="round"
              transform="rotate(-90 100 100)"
              style="transition: stroke-dasharray 0.5s"
            />
          </svg>
        </div>
        <div class="timer-display">
          <div class="time">{{ displayTime }}</div>
          <div class="label">{{ label }}</div>
        </div>
      </div>

      <div class="controls">
        <button class="ctrl-btn secondary" @click="resetTimer">重置</button>
        <button class="ctrl-btn primary" @click="toggleTimer">
          {{ isRunning ? '暂停' : '开始' }}
        </button>
      </div>
    </div>

    <div class="session-info" v-if="currentSession">
      <div class="info-item">
        <span class="label">状态</span>
        <span class="value">{{ statusText }}</span>
      </div>
      <div class="info-item">
        <span class="label">今日专注</span>
        <span class="value">{{ totalFocusMinutes }} 分钟</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useSettingsStore } from '../stores/settings'

const settingsStore = useSettingsStore()

const isRunning = ref(false)
const isPaused = ref(false)
const currentSession = ref(null)
const timeLeft = ref(25 * 60)
const totalFocusSeconds = ref(0)
const mode = ref('focus')
const displayTime = ref('25:00')
const timerInterval = ref(null)

// 从 settings store 读取时长，并监听变化
const durations = computed(() => ({
  focus: (settingsStore.settings?.focus_duration_min || 25) * 60,
  shortBreak: (settingsStore.settings?.short_break_min || 5) * 60,
  longBreak: (settingsStore.settings?.long_break_min || 15) * 60,
}))

// 当设置变化时，如果当前模式未运行，自动更新倒计时
watch(durations, (newDurations) => {
  if (!isRunning.value && !isPaused.value) {
    timeLeft.value = newDurations[mode.value]
    displayTime.value = formatTime(newDurations[mode.value])
  }
}, { deep: true })

const label = computed(() => {
  if (!isRunning.value) return isPaused.value ? '已暂停' : '准备开始'
  const labels = { focus: '专注中', shortBreak: '短休息', longBreak: '长休息' }
  return labels[mode.value]
})

const progress = computed(() => {
  const total = durations.value[mode.value]
  return ((total - timeLeft.value) / total) * 565
})

const totalFocusMinutes = computed(() => Math.floor(totalFocusSeconds.value / 60))

const statusText = computed(() => {
  if (!currentSession.value) return '未开始'
  return currentSession.value.status === 'running' ? '进行中' : '已完成'
})

function switchMode(m) {
  mode.value = m
  timeLeft.value = durations.value[m]
  displayTime.value = formatTime(durations.value[m])
  isRunning.value = false
  isPaused.value = false
  stopTimer()
}

function startTimer() {
  stopTimer()
  timerInterval.value = setInterval(() => {
    if (isRunning.value && timeLeft.value > 0) {
      timeLeft.value--
      updateDisplay()
    } else if (timeLeft.value === 0 && isRunning.value) {
      completeTimer()
    }
  }, 1000)
}

function stopTimer() {
  if (timerInterval.value) {
    clearInterval(timerInterval.value)
    timerInterval.value = null
  }
}

function updateDisplay() {
  const m = Math.floor(timeLeft.value / 60).toString().padStart(2, '0')
  const s = (timeLeft.value % 60).toString().padStart(2, '0')
  displayTime.value = `${m}:${s}`
}

function toggleTimer() {
  if (isRunning.value) {
    isRunning.value = false
    isPaused.value = true
    stopTimer()
  } else {
    isRunning.value = true
    isPaused.value = false
    startTimer()
  }
}

function resetTimer() {
  stopTimer()
  timeLeft.value = durations.value[mode.value]
  displayTime.value = formatTime(durations.value[mode.value])
  isRunning.value = false
  isPaused.value = false
}

function completeTimer() {
  stopTimer()
  isRunning.value = false
  isPaused.value = false
  totalFocusSeconds.value += durations.value[mode.value] - timeLeft.value
  timeLeft.value = durations.value.focus
  displayTime.value = formatTime(durations.value.focus)
  if (navigator.vibrate) navigator.vibrate([200, 100, 200])
  alert('⏰ 时间到！')
}

function formatTime(sec) {
  const m = Math.floor(sec / 60).toString().padStart(2, '0')
  const s = (sec % 60).toString().padStart(2, '0')
  return `${m}:${s}`
}

onMounted(() => {
  timeLeft.value = durations.value.focus
  displayTime.value = formatTime(durations.value.focus)
})

onUnmounted(() => {
  stopTimer()
})
</script>

<style scoped>
.page { padding: 16px; padding-bottom: 80px; }
.header { display: flex; justify-content: space-between; align-items: center; padding: 12px 0; }
.header h1 { font-size: 24px; font-weight: 600; color: var(--accent); }
.header .icon { font-size: 22px; }
.mode-tabs { display: flex; gap: 8px; margin-bottom: 32px; background: var(--bg-secondary); padding: 4px; border-radius: 10px; border: 1px solid var(--border-color); }
.mode-tabs span {
  flex: 1; text-align: center; padding: 8px; border-radius: 8px;
  font-size: 13px; color: var(--text-secondary); cursor: pointer; transition: all 0.2s;
}
.mode-tabs span.active { background: var(--accent); color: white; }
.timer-section { display: flex; flex-direction: column; align-items: center; padding: 20px 0; }
.timer-circle {
  width: 240px; height: 240px; border-radius: 50%; position: relative;
  display: flex; align-items: center; justify-content: center;
}
.timer-ring { position: absolute; inset: 0; }
.timer-ring svg { width: 100%; height: 100%; }
.timer-display { text-align: center; z-index: 1; }
.timer-display .time { font-size: 56px; font-weight: 700; font-family: 'JetBrains Mono', monospace; color: var(--text-primary); }
.timer-display .label { font-size: 13px; color: var(--text-secondary); margin-top: 4px; }
.controls { display: flex; gap: 16px; margin-top: 32px; }
.ctrl-btn {
  padding: 12px 36px; border-radius: 8px; border: none; font-size: 16px; cursor: pointer;
  transition: all 0.2s;
}
.ctrl-btn.primary { background: var(--accent); color: white; }
.ctrl-btn.secondary { background: var(--bg-tertiary); color: var(--text-primary); }
.session-info {
  margin-top: 32px; background: var(--bg-secondary); border-radius: 12px; padding: 16px 20px;
  display: flex; justify-content: space-around; width: 100%;
  border: 1px solid var(--border-color);
}
.info-item { text-align: center; }
.info-item .label { font-size: 12px; color: var(--text-secondary); }
.info-item .value { font-size: 15px; margin-top: 4px; color: var(--text-primary); }
</style>
