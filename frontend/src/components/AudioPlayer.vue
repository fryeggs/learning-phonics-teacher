<template>
  <el-button
    :icon="isPlaying ? VideoPause : VideoPlay"
    :circle="!label"
    size="small"
    :loading="isLoading"
    :disabled="disabled"
    :title="title"
    class="audio-player-btn"
    @click="speak"
  >
    {{ label }}
  </el-button>
</template>

<script setup lang="ts">
import { computed, ref, onUnmounted } from 'vue'
import { VideoPause, VideoPlay } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { createGenerationGuard } from '@/utils/generationGuard'
import { loadTeachingVoice } from '@/utils/voiceSelection.mjs'
import { usePreferencesStore } from '@/stores/preferences'

const props = withDefaults(defineProps<{
  text: string
  title?: string
  label?: string
  voice?: string
  rate?: number
  pitch?: number
  type?: 'word' | 'rule' | 'sentence' | 'character' | 'pinyin' | 'meaning'
  disabled?: boolean
}>(), {
  title: 'Read aloud',
  label: '',
  voice: 'en-US',
  pitch: 1,
  type: 'word'
})
const emit = defineEmits<{ played: []; finished: [] }>()

const isPlaying = ref(false)
const isLoading = ref(false)
const preferences = usePreferencesStore()
const effectiveRate = computed(() => props.rate ?? preferences.speechRate)
let utterance: SpeechSynthesisUtterance | null = null
const playbackGeneration = createGenerationGuard()
let disposed = false

const stop = () => {
  playbackGeneration.advance()
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel()
  }
  isPlaying.value = false
  isLoading.value = false
  utterance = null
}

const speak = async () => {
  if (props.disabled) return
  if (isPlaying.value || isLoading.value) {
    stop()
    return
  }
  if (!('speechSynthesis' in window)) {
    ElMessage.warning({ message: '当前浏览器不支持语音朗读', duration: 1200 })
    return
  }
  if (!props.text.trim()) {
    ElMessage.warning({ message: '没有可朗读的内容', duration: 1200 })
    return
  }

  stop()
  isLoading.value = true
  const request = playbackGeneration.capture()
  const selectedVoice = await loadTeachingVoice(window.speechSynthesis, props.voice)
  if (disposed || !playbackGeneration.isCurrent(request)) return
  if (!selectedVoice) {
    stop()
    ElMessage.error({ message: '没有找到清晰的英语教师音色，请在系统语音设置中添加英文声音', duration: 2400 })
    return
  }
  const spokenUtterance = new SpeechSynthesisUtterance(props.text)
  utterance = spokenUtterance
  spokenUtterance.lang = props.voice
  spokenUtterance.rate = props.type === 'word' ? effectiveRate.value : Math.min(effectiveRate.value + 0.08, 1)
  spokenUtterance.pitch = props.pitch
  spokenUtterance.voice = selectedVoice

  spokenUtterance.onstart = () => {
    isLoading.value = false
    isPlaying.value = true
    emit('played')
  }
  spokenUtterance.onend = () => {
    if (utterance !== spokenUtterance) return
    stop()
    emit('finished')
  }
  spokenUtterance.onerror = (event) => {
    if (utterance !== spokenUtterance) return
    const expectedStop = ['canceled', 'interrupted'].includes(event.error)
    stop()
    if (!expectedStop) ElMessage.error({ message: '朗读失败', duration: 1200 })
  }

  window.speechSynthesis.speak(spokenUtterance)
}

onUnmounted(() => {
  disposed = true
  stop()
})
</script>

<style scoped>
.audio-player-btn {
  margin-left: 8px;
  vertical-align: middle;
}
</style>
