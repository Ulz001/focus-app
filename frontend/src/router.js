import { createRouter, createWebHistory } from 'vue-router'
import PlanView from './views/PlanView.vue'
import TimerView from './views/TimerView.vue'
import StatsView from './views/StatsView.vue'
import SettingsView from './views/SettingsView.vue'

const routes = [
  { path: '/', redirect: '/plan' },
  { path: '/plan', name: 'Plan', component: PlanView },
  { path: '/timer', name: 'Timer', component: TimerView },
  { path: '/stats', name: 'Stats', component: StatsView },
  { path: '/settings', name: 'Settings', component: SettingsView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
