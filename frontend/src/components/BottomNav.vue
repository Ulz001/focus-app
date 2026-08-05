<template>
  <div class="bottom-nav">
    <router-link to="/plan" class="nav-item" :class="{ active: active === 'plan' }">
      <span class="icon">📋</span>
      <span>计划</span>
    </router-link>
    <router-link to="/timer" class="nav-item" :class="{ active: active === 'timer' }">
      <span class="icon">🍅</span>
      <span>番茄钟</span>
    </router-link>
    <router-link to="/stats" class="nav-item" :class="{ active: active === 'stats' }">
      <span class="icon">📊</span>
      <span>统计</span>
    </router-link>
    <router-link to="/settings" class="nav-item" :class="{ active: active === 'settings' }">
      <span class="icon">⚙️</span>
      <span>设置</span>
    </router-link>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const active = computed(() => {
  const map = { '/plan': 'plan', '/timer': 'timer', '/stats': 'stats', '/settings': 'settings' }
  return map[route.path] || 'plan'
})
</script>

<style scoped>
.bottom-nav {
  position: fixed; bottom: 0; left: 50%; transform: translateX(-50%);
  width: 100%; max-width: 430px;
  background: var(--bg-secondary); border-top: 1px solid var(--border-color);
  display: flex; justify-content: space-around; padding: 10px 0;
  z-index: 100;
}
.nav-item {
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  color: var(--text-secondary); font-size: 11px; text-decoration: none;
  transition: color 0.2s;
}
.nav-item.active { color: var(--accent); }
.nav-item .icon { font-size: 22px; }
</style>
