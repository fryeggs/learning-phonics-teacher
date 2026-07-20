import { onMounted, onUnmounted, ref } from 'vue'

export const useAppUpdateMonitor = (currentBuildId: string, intervalMs = 60000) => {
  const updateAvailable = ref(false)
  let updateTimer: number | null = null
  let activeController: AbortController | null = null
  let disposed = false

  const checkForUpdate = async () => {
    if (
      !currentBuildId
      || updateAvailable.value
      || disposed
      || document.visibilityState !== 'visible'
      || activeController
    ) return

    const controller = new AbortController()
    activeController = controller
    try {
      const response = await fetch(`/version.json?t=${Date.now()}`, {
        cache: 'no-store',
        signal: controller.signal,
      })
      if (!response.ok) return
      const latest = await response.json()
      if (!disposed && activeController === controller) {
        updateAvailable.value = Boolean(latest.buildId && latest.buildId !== currentBuildId)
      }
    } catch {
      // Offline learning and canceled teardown checks should stay silent.
    } finally {
      if (activeController === controller) activeController = null
    }
  }

  const checkWhenVisible = () => {
    if (document.visibilityState === 'visible') void checkForUpdate()
  }
  const reloadApp = () => window.location.reload()

  onMounted(() => {
    void checkForUpdate()
    updateTimer = window.setInterval(() => void checkForUpdate(), intervalMs)
    document.addEventListener('visibilitychange', checkWhenVisible)
  })

  onUnmounted(() => {
    disposed = true
    if (updateTimer !== null) window.clearInterval(updateTimer)
    document.removeEventListener('visibilitychange', checkWhenVisible)
    activeController?.abort()
    activeController = null
  })

  return { updateAvailable, reloadApp }
}
