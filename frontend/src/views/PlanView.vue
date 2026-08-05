<template>
  <div class="page">
    <div class="header">
      <h1>醒着</h1>
      <span class="icon" @click="$router.push('/settings')">🔔</span>
    </div>

    <div class="date-bar">
      <span>{{ todayText }}</span>
      <span class="hint">最多 5 个任务</span>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="tasks.length === 0" class="empty">
      <div class="empty-icon">🌅</div>
      <div>今日任务为空</div>
      <div class="empty-hint">点击下方 + 添加计划</div>
    </div>

    <div class="task-list">
      <div
        v-for="task in tasks"
        :key="task.id"
        class="task-item"
        :class="{ completed: task.status === 'completed' }"
      >
        <div class="checkbox" :class="{ checked: task.status === 'completed' }"
             @click="toggleTask(task.id)">
          <span v-if="task.status === 'completed'">✓</span>
        </div>
        <div class="task-content">
          <div class="task-title">{{ task.title }}</div>
          <div class="task-meta">
            <span class="priority" :class="task.priority">{{ priorityText(task.priority) }}</span>
            <span v-if="task.inherited_from_id" class="inherited">昨日未结</span>
          </div>
        </div>
        <span class="delete" @click="removeTask(task.id)">×</span>
      </div>
    </div>

    <button class="add-btn" @click="showAdd = true">+</button>

    <div class="add-modal-mask" v-if="showAdd" @click="showAdd = false">
      <div class="add-modal" @click.stop>
        <h3>添加今日任务</h3>
        <input
          class="input"
          v-model="form.title"
          placeholder="任务名称"
          autofocus
          @keydown.enter="submitTask"
        />
        <div class="input-row">
          <span class="input-label">预计时长</span>
          <div class="duration-control">
            <button class="dur-btn" @click="form.estimated_duration_min = Math.max(5, form.estimated_duration_min - 5)">−</button>
            <span class="dur-value">{{ form.estimated_duration_min }} 分钟</span>
            <button class="dur-btn" @click="form.estimated_duration_min += 5">+</button>
          </div>
        </div>
        <div class="priority-selector">
          <span :class="{ active: form.priority === 'high' }" @click="form.priority = 'high'">紧急</span>
          <span :class="{ active: form.priority === 'medium' }" @click="form.priority = 'medium'">一般</span>
          <span :class="{ active: form.priority === 'low' }" @click="form.priority = 'low'">低优</span>
        </div>
        <div class="modal-actions">
          <button class="btn cancel" @click="showAdd = false">取消</button>
          <button class="btn confirm" @click="submitTask">添加</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTaskStore } from '../stores/task'
import { showToast } from 'vant'

const taskStore = useTaskStore()
const tasks = computed(() => taskStore.tasks)
const loading = computed(() => taskStore.loading)
const showAdd = ref(false)
const form = ref({ title: '', estimated_duration_min: 25, priority: 'medium' })

const todayText = computed(() => {
  const d = new Date()
  return `${d.getMonth() + 1}月${d.getDate()}日 星期${'日一二三四五六'[d.getDay()]}`
})

onMounted(() => {
  taskStore.loadTasks()
})

function priorityText(p) {
  return { high: '紧急', medium: '一般', low: '低优' }[p] || p
}

async function toggleTask(id) {
  await taskStore.toggleTask(id)
}

async function removeTask(id) {
  await taskStore.removeTask(id)
}

async function submitTask() {
  const title = form.value.title.trim()
  if (!title) {
    showToast('请输入任务名称')
    return
  }
  try {
    await taskStore.addTask({
      title: title,
      deadline: new Date(Date.now() + 12 * 3600000).toISOString(),
      priority: form.value.priority,
      estimated_duration_min: form.value.estimated_duration_min,
    })
    form.value = { title: '', estimated_duration_min: 25, priority: 'medium' }
    showAdd.value = false
    showToast('✅ 任务已添加')
  } catch (e) {
    showToast(e.response?.data?.detail || '添加失败')
  }
}
</script>

<style scoped>
.page { padding: 16px; padding-bottom: 80px; }
.header { display: flex; justify-content: space-between; align-items: center; padding: 12px 0; }
.header h1 { font-size: 24px; font-weight: 600; color: var(--accent); }
.header .icon { font-size: 22px; cursor: pointer; }
.date-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; font-size: 13px; color: var(--text-secondary); }
.empty { text-align: center; padding: 60px 20px; color: var(--text-secondary); }
.empty-icon { font-size: 48px; margin-bottom: 12px; }
.empty-hint { font-size: 13px; margin-top: 8px; }
.task-list { display: flex; flex-direction: column; gap: 10px; }
.task-item {
  display: flex; align-items: center; gap: 12px;
  background: var(--bg-secondary); padding: 14px 16px; border-radius: 12px;
  border: 1px solid var(--border-color);
}
.task-item.completed { opacity: 0.5; }
.task-item.completed .task-title { text-decoration: line-through; }
.checkbox {
  width: 22px; height: 22px; border: 2px solid var(--border-color); border-radius: 5px;
  display: flex; align-items: center; justify-content: center; cursor: pointer;
  font-size: 13px; color: white; flex-shrink: 0;
}
.checkbox.checked { background: var(--accent); border-color: var(--accent); }
.task-content { flex: 1; min-width: 0; }
.task-title { font-size: 15px; margin-bottom: 4px; }
.task-meta { display: flex; gap: 8px; font-size: 11px; }
.priority { padding: 2px 6px; border-radius: 4px; }
.priority.high { background: #f87171; color: white; }
.priority.medium { background: #fbbf24; color: #1a1a1a; }
.priority.low { background: var(--bg-tertiary); color: var(--text-primary); }
.inherited { background: #fbbf24; color: #1a1a1a; padding: 2px 6px; border-radius: 4px; font-size: 10px; }
.delete { color: var(--text-secondary); font-size: 22px; cursor: pointer; }
.delete:hover { color: #f87171; }
.add-btn {
  position: fixed; bottom: 76px; right: calc(50% - 185px);
  width: 52px; height: 52px; background: var(--accent); border-radius: 50%;
  border: none; color: white; font-size: 28px; cursor: pointer;
  box-shadow: 0 4px 16px rgba(255, 107, 53, 0.4);
  display: flex; align-items: center; justify-content: center;
}
.add-modal-mask {
  position: fixed; inset: 0; background: rgba(0,0,0,0.6);
  z-index: 200; display: flex; align-items: flex-end;
}
.add-modal {
  background: var(--bg-secondary); border-radius: 20px 20px 0 0;
  padding: 24px 20px 32px; width: 100%; max-width: 430px; margin: 0 auto;
  border: 1px solid var(--border-color); border-bottom: none;
}
.add-modal h3 { margin-bottom: 16px; font-size: 17px; color: var(--text-primary); }
.input {
  width: 100%; padding: 12px 14px; background: var(--bg-input);
  border: 1px solid var(--border-color); border-radius: 10px;
  color: var(--text-primary); font-size: 16px; outline: none;
}
.input:focus { border-color: var(--accent); }
.input-row {
  display: flex; align-items: center; justify-content: space-between;
  margin: 16px 0;
}
.input-label { font-size: 14px; color: var(--text-primary); }
.duration-control { display: flex; align-items: center; gap: 12px; }
.dur-btn {
  width: 32px; height: 32px; border-radius: 8px; border: none;
  background: var(--bg-tertiary); color: var(--text-primary); font-size: 18px; cursor: pointer;
}
.dur-value { font-size: 14px; min-width: 80px; text-align: center; color: var(--text-primary); }
.priority-selector { display: flex; gap: 8px; margin: 12px 0; }
.priority-selector span {
  flex: 1; text-align: center; padding: 10px; border-radius: 8px;
  background: var(--bg-tertiary); cursor: pointer; font-size: 13px; color: var(--text-primary);
}
.priority-selector span.active { background: var(--accent); color: white; }
.modal-actions { display: flex; gap: 12px; margin-top: 16px; }
.btn { flex: 1; padding: 13px; border-radius: 10px; border: none; font-size: 15px; cursor: pointer; }
.btn.cancel { background: var(--bg-tertiary); color: var(--text-primary); }
.btn.confirm { background: var(--accent); color: white; font-weight: 600; }
.loading { text-align: center; padding: 40px; color: var(--text-secondary); }
</style>
