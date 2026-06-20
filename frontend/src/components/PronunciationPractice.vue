<template>
  <section class="pronunciation-practice">
    <div class="practice-head">
      <div>
        <strong>跟读检测</strong>
        <p>请清楚读出：<span>{{ word }}</span></p>
      </div>
    </div>

    <div class="listen-actions">
      <AudioPlayer :text="word" label="1. 正常听" title="播放正常速度发音" />
      <AudioPlayer :text="word" label="2. 慢速听" title="播放慢速发音" :rate="0.62" />
      <el-button
        type="primary"
        :icon="Microphone"
        :loading="isListening"
        :disabled="!isSupported"
        @click="startListening"
      >
        {{ isListening ? '正在听...' : '3. 开始跟读' }}
      </el-button>
    </div>

    <el-alert v-if="!isSupported" type="warning" show-icon title="当前浏览器不支持英语语音识别，请使用最新版 Chrome。" />
    <el-alert v-else-if="errorMessage" type="warning" show-icon :title="errorMessage" />
    <div v-else-if="assessment" class="result" :class="assessment.isCorrect ? 'correct' : 'retry'">
      <strong>{{ assessment.isCorrect ? '识别正确' : '请再读一次' }}</strong>
      <p>系统识别为：{{ assessment.transcript || '未识别到清晰单词' }}</p>
      <p v-if="assessment.isCorrect">连续正确 {{ consecutiveCorrect }}/2 次，{{ consecutiveCorrect >= 2 ? '本轮跟读通过。' : '再读对一次完成本轮。' }}</p>
      <p v-else>目标单词是 {{ word }}，请听标准发音后放慢速度重试。</p>
    </div>

    <p class="boundary">该功能判断浏览器能否听懂目标单词，不能替代专业音素评分，也不会单独判定掌握。</p>
  </section>
</template>

<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import { Microphone } from '@element-plus/icons-vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import { assessPronunciation, type PronunciationAssessment } from '@/utils/pronunciation.mjs'

const props = defineProps<{ word: string }>()
const emit = defineEmits<{ assessed: [result: PronunciationAssessment] }>()

interface SpeechRecognitionInstance {
  lang: string
  continuous: boolean
  interimResults: boolean
  maxAlternatives: number
  start: () => void
  abort: () => void
  onresult: ((event: any) => void) | null
  onerror: ((event: any) => void) | null
  onend: (() => void) | null
}

type SpeechRecognitionConstructor = new () => SpeechRecognitionInstance
const recognitionConstructor = computed(() => {
  const browserWindow = window as typeof window & {
    SpeechRecognition?: SpeechRecognitionConstructor
    webkitSpeechRecognition?: SpeechRecognitionConstructor
  }
  return browserWindow.SpeechRecognition || browserWindow.webkitSpeechRecognition || null
})

const isSupported = computed(() => !!recognitionConstructor.value)
const isListening = ref(false)
const errorMessage = ref('')
const assessment = ref<PronunciationAssessment | null>(null)
const consecutiveCorrect = ref(0)
let recognition: SpeechRecognitionInstance | null = null

const startListening = () => {
  const Recognition = recognitionConstructor.value
  if (!Recognition || isListening.value) return

  errorMessage.value = ''
  assessment.value = null
  recognition = new Recognition()
  recognition.lang = 'en-US'
  recognition.continuous = false
  recognition.interimResults = false
  recognition.maxAlternatives = 5
  recognition.onresult = (event) => {
    const alternatives = Array.from(event.results[0] || []).map((item: any) => item.transcript || '')
    const result = assessPronunciation(props.word, alternatives)
    assessment.value = result
    consecutiveCorrect.value = result.isCorrect ? consecutiveCorrect.value + 1 : 0
    emit('assessed', result)
  }
  recognition.onerror = (event) => {
    const messages: Record<string, string> = {
      'not-allowed': '麦克风权限未开启。请在浏览器地址栏旁允许使用麦克风后重试。',
      'no-speech': '没有听到清晰语音，请靠近麦克风再读一次。',
      network: '语音识别服务暂时不可用，请稍后重试。'
    }
    errorMessage.value = messages[event.error] || '语音识别失败，请重新尝试。'
  }
  recognition.onend = () => {
    isListening.value = false
    recognition = null
  }
  isListening.value = true
  recognition.start()
}

onUnmounted(() => recognition?.abort())
</script>

<style scoped>
.pronunciation-practice {
  display: grid;
  gap: 10px;
  border-top: 1px solid #dbe3ef;
  padding-top: 14px;
}

.practice-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.listen-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.practice-head p,
.result p,
.boundary {
  margin: 5px 0 0;
  color: #475569;
}

.practice-head span {
  color: #1d4ed8;
  font-size: 22px;
  font-weight: 800;
}

.result {
  border-left: 4px solid #f59e0b;
  background: #fffbeb;
  padding: 10px 12px;
}

.result.correct {
  border-left-color: #22c55e;
  background: #f0fdf4;
}

.boundary {
  font-size: 13px;
}
</style>
