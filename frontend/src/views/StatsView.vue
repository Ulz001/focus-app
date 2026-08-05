<template>
  <div class="page">
    <div class="header">
      <h1>统计</h1>
      <span class="icon">📊</span>
    </div>

    <div class="date-nav">
      <button @click="changeDate(-1)">‹</button>
      <span>{{ currentDateText }}</span>
      <button @click="changeDate(1)" :disabled="isToday">›</button>
    </div>

    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-value">{{ stats.tasks_completed }}</div>
        <div class="stat-label">完成任务</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ stats.tasks_total - stats.tasks_completed }}</div>
        <div class="stat-label">未完成</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ stats.pomo_sessions }}</div>
        <div class="stat-label">番茄数</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ stats.pomo_minutes }}m</div>
        <div class="stat-label">专注时长</div>
      </div>
    </div>

    <div class="completion-rate">
      <div class="rate-label">今日完成率</div>
      <div class="rate-bar">
        <div class="rate-fill" :style="{ width: stats.rate + '%' }"></div>
      </div>
      <div class="rate-value">{{ stats.rate }}%</div>
    </div>

    <div class="history-section">
      <h3>近7天趋势</h3>
      <div class="history-chart">
        <div v-for="day in history" :key="day.date" class="chart-item">
          <div class="chart-bar" :style="{ height: Math.max(day.rate, 5) + '%', background: day.rate >= 80 ? '#4ade80' : day.rate >= 50 ? 'var(--accent)' : '#f87171' }"></div>
          <div class="chart-label">{{ day.label }}</div>
          <div class="chart-value">{{ day.rate }}%</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTaskStore } from '../stores/task'

const taskStore = useTaskStore()
const currentDay = ref(new Date())

const currentDateText = computed(() => {
  const d = currentDay.value
  return `${d.getMonth() + 1}月${d.getDate()}日`
})

const isToday = computed(() => {
  const today = new Date()
  return currentDay.value.toDateString() === today.toDateString()
})

const stats = ref({ tasks_completed: 0, tasks_total: 0, pomo_sessions: 0, pomo_minutes: 0, rate: 0 })
const history = ref([])

function changeDate(delta) {
  currentDay.value = new Date(currentDay.value.getTime() + delta * 86400000)
  loadData()
}

async function loadData() {
  const dateStr = currentDay.value.toISOString().slice(0, 10)
  await Promise.all([
    taskStore.loadStats(dateStr),
    taskStore.loadHistory(7),
  ])
  if (taskStore.dailyStats) {
    stats.value = {
      tasks_completed: taskStore.dailyStats.completed || 0,
      tasks_total: taskStore.dailyStats.total || 0,
      pomo_sessions: 0,
      pomo_minutes: 0,
      rate: taskStore.dailyStats.completion_rate || 0,
    }
  }
  if (taskStore.history.length > 0) {
    history.value = taskStore.history.slice(0, 7).map(d => ({
      ...d,
      label: d.date.slice(5),
    }))
  }
}

onMounted(loadData)
</script>

<style scoped>
.page { padding: 16px; padding-bottom: 80px; }
.header { display: flex; justify-content: space-between; align-items: center; padding: 12px 0; }
.header h1 { font-size: 24px; font-weight: 600; color: var(--accent); }
.header .icon { font-size: 22px; }
.date-nav { display: flex; align-items: center; gap: 16px; margin-bottom: 20px; }
.date-nav button {
  background: var(--bg-secondary); border: 1px solid var(--border-color);
  color: var(--text-primary); width: 32px; height: 32px; border-radius: 8px;
  font-size: 18px; cursor: pointer;
}
.date-nav button:disabled { opacity: 0.3; }
.date-nav span { font-size: 15px; color: var(--text-primary); }
.stats-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 16px; }
.stat-card { background: var(--bg-secondary); padding: 16px; border-radius: 12px; text-align: center; border: 1px solid var(--border-color); }
.stat-value { font-size: 28px; font-weight: 700; color: var(--accent); }
.stat-label { font-size: 12px; color: var(--text-secondary); margin-top: 4px; }
.completion-rate { background: var(--bg-secondary); padding: 16px; border-radius: 12px; margin-bottom: 20px; border: 1px solid var(--border-color); }
.rate-label { font-size: 13px; color: var(--text-secondary); margin-bottom: 8px; }
.rate-bar { height: 8px; background: var(--bg-tertiary); border-radius: 4px; overflow: hidden; }
.rate-fill { height: 100%; background: linear-gradient(90deg, var(--accent), #ff8c42); border-radius: 4px; transition: width 0.5s; }
.rate-value { font-size: 13px; color: var(--text-secondary); margin-top: 6px; text-align: right; }
.history-section h3 { font-size: 15px; margin-bottom: 12px; color: var(--text-primary); }
.history-chart { display: flex; gap: 8px; background: var(--bg-secondary); padding: 16px; border-radius: 12px; border: 1px solid var(--border-color); }
.chart-item { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 4px; }
.chart-bar { width: 100%; min-height: 4px; border-radius: 2px; transition: height 0.3s; }
.chart-label { font-size: 10px; color: var(--text-secondary); }
.chart-value { font-size: 10px; color: var(--text-primary); }
</style>
