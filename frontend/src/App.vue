<template>
  <div id="app" :class="currentTheme">
    <router-view />
    <BottomNav />
  </div>
</template>

<script setup>
import { computed, watch } from 'vue'
import { useSettingsStore } from './stores/settings'
import BottomNav from './components/BottomNav.vue'

const settingsStore = useSettingsStore()

const currentTheme = computed(() => {
  const t = settingsStore.settings?.theme
  return t === 'light' ? 'light' : 'dark'
})

watch(currentTheme, (theme) => {
  document.documentElement.className = theme
})
</script>
