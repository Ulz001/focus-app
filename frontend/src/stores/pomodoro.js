import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { startPomodoro, completePomodoro, getSessions, getDailyPomoStats } from '../services/api'

export const usePomodoroStore = defineStore('pomodoro', () => {
  const isRunning = ref(false)
  const isPaused = ref(false)
  const currentSession = ref(null)
  const timeLeft = ref(25 * 60)
  const totalFocusSeconds = ref(0)
  const mode = ref('focus') // focus | shortBreak | longBreak

  async function loadSession() {
    try {
      const sessions = await getSessions(1)
      if (sessions.length > 0) {
        currentSession.value = sessions[0]
        if (sessions[0].status === 'running') {
          isRunning.value = true
        }
      }
    } catch (e) {
      console.error('Failed to load session', e)
    }
  }

  async function start(sessionData = {}) {
    const session = await startPomodoro(sessionData)
    currentSession.value = session
    isRunning.value = true
    isPaused.value = false
    timeLeft.value = session.focus_duration_sec
  }

  function pause() {
    isRunning.value = false
    isPaused.value = true
  }

  function resume() {
    isRunning.value = true
    isPaused.value = false
  }

  function reset(seconds = 25 * 60) {
    isRunning.value = false
    isPaused.value = false
    timeLeft.value = seconds
  }

  async function complete() {
    if (currentSession.value) {
      await completePomodoro(currentSession.value.id)
    }
    isRunning.value = false
    isPaused.value = false
    totalFocusSeconds.value += (25 * 60) - timeLeft.value
    timeLeft.value = 25 * 60
    currentSession.value = null
  }

  function setMode(newMode) {
    mode.value = newMode
    if (newMode === 'focus') {
      timeLeft.value = 25 * 60
    } else if (newMode === 'shortBreak') {
      timeLeft.value = 5 * 60
    } else {
      timeLeft.value = 15 * 60
    }
    isRunning.value = false
    isPaused.value = false
  }

  return {
    isRunning, isPaused, currentSession, timeLeft,
    totalFocusSeconds, mode,
    loadSession, start, pause, resume, reset, complete, setMode,
  }
})
