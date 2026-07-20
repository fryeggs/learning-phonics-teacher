import { defineStore } from 'pinia'
import { ref, watch } from 'vue'
import { readStorageJson, writeStorageJson } from '@/utils/browserStorage'

const STORAGE_KEY = 'phonics-teacher-preferences-v1'

interface SavedPreferences {
  speechRate?: number
  dailyGoal?: number
  dailyMinutes?: number
  showIpa?: boolean
}

const clamp = (value: number, min: number, max: number) => Math.min(max, Math.max(min, value))

const loadSaved = (): SavedPreferences => {
  if (typeof window === 'undefined') return {}
  return readStorageJson<SavedPreferences>(window.localStorage, STORAGE_KEY) ?? {}
}

export const usePreferencesStore = defineStore('preferences', () => {
  const saved = loadSaved()
  const speechRate = ref(clamp(Number(saved.speechRate) || 0.82, 0.6, 1))
  const dailyGoal = ref(clamp(Number(saved.dailyGoal ?? saved.dailyMinutes) || 10, 5, 60))
  const showIpa = ref(saved.showIpa !== false)

  watch([speechRate, dailyGoal, showIpa], () => {
    if (typeof window === 'undefined') return
    writeStorageJson(window.localStorage, STORAGE_KEY, {
      speechRate: speechRate.value,
      dailyGoal: dailyGoal.value,
      showIpa: showIpa.value,
    })
  }, { deep: true })

  const update = (next: SavedPreferences) => {
    if (next.speechRate !== undefined) speechRate.value = clamp(Number(next.speechRate), 0.6, 1)
    const nextDailyGoal = next.dailyGoal ?? next.dailyMinutes
    if (nextDailyGoal !== undefined) dailyGoal.value = clamp(Number(nextDailyGoal), 5, 60)
    if (next.showIpa !== undefined) showIpa.value = Boolean(next.showIpa)
  }

  return { speechRate, dailyGoal, showIpa, update }
})
