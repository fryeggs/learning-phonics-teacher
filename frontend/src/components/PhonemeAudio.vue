<template>
  <el-button
    :icon="isPlaying ? VideoPause : VideoPlay"
    size="small"
    :loading="isLoading"
    :title="title"
    @click="toggle"
  >
    {{ label }}
  </el-button>
</template>

<script setup lang="ts">
import { onUnmounted, ref } from 'vue'
import { VideoPause, VideoPlay } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { createGenerationGuard } from '@/utils/generationGuard'

const props = withDefaults(defineProps<{
  src?: string
  srcs?: string[]
  label?: string
  title?: string
}>(), {
  label: '听这个音',
  title: '播放这个音本身'
})
const emit = defineEmits<{ played: []; finished: [] }>()

const isLoading = ref(false)
const isPlaying = ref(false)
let audio: HTMLAudioElement | null = null
let currentIndex = 0
const playbackGeneration = createGenerationGuard()

const playlist = () => (props.srcs?.length ? props.srcs : props.src ? [props.src] : [])

const stop = () => {
  playbackGeneration.advance()
  const activeAudio = audio
  audio = null
  if (activeAudio) {
    activeAudio.onplaying = null
    activeAudio.onended = null
    activeAudio.onerror = null
    activeAudio.pause()
    activeAudio.currentTime = 0
  }
  currentIndex = 0
  isLoading.value = false
  isPlaying.value = false
}

const playNext = async (request: number) => {
  if (!playbackGeneration.isCurrent(request)) return
  const sources = playlist()
  if (currentIndex >= sources.length) {
    stop()
    return
  }
  const nextAudio = new Audio(sources[currentIndex])
  audio = nextAudio
  nextAudio.onplaying = () => {
    if (!playbackGeneration.isCurrent(request) || audio !== nextAudio) return
    isLoading.value = false
    isPlaying.value = true
    if (currentIndex === 0) emit('played')
  }
  nextAudio.onended = () => {
    if (!playbackGeneration.isCurrent(request) || audio !== nextAudio) return
    currentIndex += 1
    if (currentIndex < sources.length) void playNext(request)
    else {
      stop()
      emit('finished')
    }
  }
  nextAudio.onerror = () => {
    if (!playbackGeneration.isCurrent(request) || audio !== nextAudio) return
    stop()
    ElMessage.error({ message: '这个音的示范音频加载失败', duration: 1600 })
  }
  try {
    await nextAudio.play()
  } catch {
    if (!playbackGeneration.isCurrent(request) || audio !== nextAudio) return
    stop()
    ElMessage.error({ message: '无法播放这个音，请重试', duration: 1600 })
  }
}

const toggle = async () => {
  if (isPlaying.value || isLoading.value) {
    stop()
    return
  }
  stop()
  if (!playlist().length) {
    ElMessage.warning({ message: '没有可播放的示范音频', duration: 1600 })
    return
  }
  isLoading.value = true
  await playNext(playbackGeneration.capture())
}

onUnmounted(stop)
</script>
