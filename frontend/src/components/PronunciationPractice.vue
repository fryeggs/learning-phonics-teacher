<template>
  <section class="pronunciation-practice" :class="{ compact }">
    <div class="practice-head">
      <div>
        <strong>{{ title }}</strong>
        <p>请清楚读出：<span>{{ word }}</span></p>
        <template v-if="showCues">
          <p v-if="phoneme" class="phonetic-line"><b>国际音标</b> {{ phoneme }}</p>
          <p v-if="soundHint" class="mouth-cue"><b>中文口型提示</b> {{ soundHint }}</p>
        </template>
      </div>
    </div>

    <div v-if="showReferenceAudio" class="listen-actions">
      <AudioPlayer :text="word" label="1. 正常听" title="播放正常速度发音" @finished="markReferenceHeard" />
      <AudioPlayer :text="word" label="2. 慢速听" title="播放慢速发音" :rate="0.62" @finished="markReferenceHeard" />
    </div>

    <div class="microphone-row">
      <el-button
        type="primary"
        :icon="Microphone"
        :loading="isPreparing"
        :disabled="!readiness.canCapture || !referenceHeard || isPreparing || isListening || isFinalizing"
        @click="startListening"
      >
        {{ isListening ? '麦克风正在听…' : startLabel }}
      </el-button>
      <span class="mic-status" :class="micStage" aria-live="polite">
        <i aria-hidden="true"></i>{{ statusLabel }}
      </span>
    </div>

    <el-alert v-if="readiness.reason === 'insecure-context'" type="warning" show-icon :closable="false">
      <template #title>
        当前是 HTTP 页面，浏览器会拦截麦克风。
        <a v-if="secureAppUrl" :href="secureAppUrl">打开 HTTPS 安全学习入口</a>
      </template>
    </el-alert>
    <el-alert
      v-else-if="readiness.reason === 'capture-unsupported'"
      type="warning"
      show-icon
      :closable="false"
      title="当前浏览器不能采集麦克风，请使用最新版 Chrome、Edge 或 Safari。"
    />
    <el-alert
      v-else-if="readiness.reason === 'recording-only'"
      type="info"
      show-icon
      :closable="false"
      title="这个浏览器可以录音回放，但不能自动识别英语；请和示范音对照。"
    />
    <el-alert v-else-if="errorMessage" type="warning" show-icon :closable="false" :title="errorMessage" />

    <div v-if="assessment" class="result" :class="assessment.isCorrect ? 'correct' : 'retry'">
      <strong v-if="assessment.assessmentKind === 'recording-only'">录音完成，请回放比较</strong>
      <strong v-else>{{ assessment.isCorrect ? '浏览器听懂了' : '请再读一次' }}</strong>
      <template v-if="assessment.assessmentKind === 'speech-recognition'">
        <p>系统识别为：{{ assessment.transcript || '未识别到清晰内容' }}</p>
        <p v-if="assessment.isCorrect">
          听懂度 {{ assessment.score }}%；连续成功 {{ consecutiveCorrect }}/{{ requiredCorrect }} 次。
        </p>
        <p v-else>先听示范，注意目标音，再放慢速度重试。</p>
      </template>
    </div>

    <div v-if="recordedAudioUrl" class="self-playback">
      <b>听听自己刚才怎么读</b>
      <audio :src="recordedAudioUrl" controls preload="metadata">当前浏览器不能播放这段录音。</audio>
    </div>

    <details class="boundary">
      <summary>检测说明与隐私</summary>
      <p>自动结果只表示浏览器是否听懂整个{{ isPhrase ? '句子' : '单词' }}，不是专业音素评分，也不会单独判定掌握。录音只在本机临时回放，不上传服务器。</p>
    </details>
  </section>
</template>

<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import { Microphone } from '@element-plus/icons-vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import { captureDurationMs, microphoneErrorMessage, microphoneReadiness, requestMicrophone } from '@/utils/microphone.mjs'
import { assessPronunciation, type PronunciationAssessment } from '@/utils/pronunciation.mjs'

const props = withDefaults(defineProps<{
  word: string
  phoneme?: string
  soundHint?: string
  title?: string
  startLabel?: string
  showReferenceAudio?: boolean
  compact?: boolean
  requiredCorrect?: number
  showCues?: boolean
}>(), {
  phoneme: '',
  soundHint: '',
  title: '跟读检测',
  startLabel: '3. 开麦跟读',
  showReferenceAudio: true,
  compact: false,
  requiredCorrect: 2,
  showCues: true,
})

const emit = defineEmits<{ assessed: [result: PronunciationAssessment] }>()

interface SpeechRecognitionAlternativeLike {
  transcript?: string
}

type SpeechRecognitionResultLike = ArrayLike<SpeechRecognitionAlternativeLike>

interface SpeechRecognitionResultEventLike {
  results: ArrayLike<SpeechRecognitionResultLike>
}

interface SpeechRecognitionErrorEventLike {
  error: string
}

interface SpeechRecognitionInstance {
  lang: string
  continuous: boolean
  interimResults: boolean
  maxAlternatives: number
  start: () => void
  stop: () => void
  abort: () => void
  onstart: (() => void) | null
  onaudiostart: (() => void) | null
  onspeechstart: (() => void) | null
  onresult: ((event: SpeechRecognitionResultEventLike) => void) | null
  onerror: ((event: SpeechRecognitionErrorEventLike) => void) | null
  onend: (() => void) | null
}

type SpeechRecognitionConstructor = new () => SpeechRecognitionInstance
const browserWindow = window as typeof window & {
  SpeechRecognition?: SpeechRecognitionConstructor
  webkitSpeechRecognition?: SpeechRecognitionConstructor
}
const recognitionConstructor = computed(() => browserWindow.SpeechRecognition || browserWindow.webkitSpeechRecognition || null)
const readiness = computed(() => microphoneReadiness({
  secureContext: window.isSecureContext,
  hasMediaDevices: Boolean(navigator.mediaDevices?.getUserMedia),
  hasSpeechRecognition: Boolean(recognitionConstructor.value),
  hasMediaRecorder: typeof MediaRecorder !== 'undefined',
}))
const secureAppUrl = String(import.meta.env.VITE_SECURE_APP_URL || '')
const isPhrase = computed(() => props.word.trim().includes(' '))
const referenceHeard = ref(!props.showReferenceAudio)
const isPreparing = ref(false)
const isListening = ref(false)
const isFinalizing = ref(false)
const micStage = ref<'idle' | 'preparing' | 'listening' | 'speech' | 'finished'>('idle')
const errorMessage = ref('')
const assessment = ref<PronunciationAssessment | null>(null)
const consecutiveCorrect = ref(0)
const recordedAudioUrl = ref('')
const statusLabel = computed(() => !referenceHeard.value ? '先听完示范音' : ({
  idle: '等待开麦',
  preparing: '正在请求麦克风权限',
  listening: '麦克风已启动，正在听',
  speech: '已听到声音，请读完',
  finished: '本次收音已结束',
}[micStage.value]))

let recognition: SpeechRecognitionInstance | null = null
let mediaStream: MediaStream | null = null
let mediaRecorder: MediaRecorder | null = null
let recordedChunks: Blob[] = []
let captureTimer: number | null = null
let receivedResult = false
let disposed = false

const markReferenceHeard = () => { referenceHeard.value = true }

const releaseRecordedAudio = () => {
  if (!recordedAudioUrl.value) return
  URL.revokeObjectURL(recordedAudioUrl.value)
  recordedAudioUrl.value = ''
}

const clearTimer = () => {
  if (captureTimer !== null) window.clearTimeout(captureTimer)
  captureTimer = null
}

const stopTracks = (stream = mediaStream) => {
  stream?.getTracks().forEach(track => track.stop())
  if (mediaStream === stream) mediaStream = null
}

const stopRecorder = () => {
  if (mediaRecorder?.state === 'recording') {
    isFinalizing.value = true
    mediaRecorder.stop()
  }
  else stopTracks()
}

const prepareRecorder = () => {
  if (!mediaStream || typeof MediaRecorder === 'undefined') return
  const stream = mediaStream
  recordedChunks = []
  const recorder = new MediaRecorder(stream)
  const mimeType = recorder.mimeType || 'audio/webm'
  mediaRecorder = recorder
  recorder.ondataavailable = event => {
    if (event.data.size) recordedChunks.push(event.data)
  }
  recorder.onstop = () => {
    releaseRecordedAudio()
    if (!disposed && recordedChunks.length) {
      recordedAudioUrl.value = URL.createObjectURL(new Blob(recordedChunks, { type: mimeType }))
    }
    recordedChunks = []
    if (mediaRecorder === recorder) mediaRecorder = null
    stopTracks(stream)
    isFinalizing.value = false
  }
  recorder.start()
}

const emitRecordingOnly = () => {
  const result: PronunciationAssessment = {
    target: props.word.toLowerCase(),
    transcript: '',
    alternatives: [],
    isCorrect: false,
    score: 0,
    assessmentKind: 'recording-only',
  }
  assessment.value = result
  emit('assessed', result)
}

const finishRecordingOnly = () => {
  clearTimer()
  isListening.value = false
  micStage.value = 'finished'
  stopRecorder()
  emitRecordingOnly()
}

const finishRecognition = () => {
  clearTimer()
  isListening.value = false
  micStage.value = 'finished'
  stopRecorder()
  recognition = null
  if (!receivedResult && !errorMessage.value) {
    errorMessage.value = '没有获得识别结果，请靠近麦克风再试一次。'
  }
  if (!receivedResult) emitRecordingOnly()
}

const startRecognition = (Recognition: SpeechRecognitionConstructor) => {
  recognition = new Recognition()
  recognition.lang = 'en-US'
  recognition.continuous = false
  recognition.interimResults = false
  recognition.maxAlternatives = 5
  recognition.onstart = () => { micStage.value = 'listening' }
  recognition.onaudiostart = () => { micStage.value = 'listening' }
  recognition.onspeechstart = () => { micStage.value = 'speech' }
  recognition.onresult = event => {
    receivedResult = true
    const alternatives = Array.from(event.results[0] || []).map(item => item.transcript || '')
    const result = assessPronunciation(props.word, alternatives)
    assessment.value = result
    consecutiveCorrect.value = result.isCorrect ? consecutiveCorrect.value + 1 : 0
    emit('assessed', result)
  }
  recognition.onerror = event => {
    errorMessage.value = microphoneErrorMessage(event.error)
  }
  recognition.onend = finishRecognition
  recognition.start()
  captureTimer = window.setTimeout(
    () => recognition?.stop(),
    captureDurationMs(props.word, true),
  )
}

const startListening = async () => {
  if (!readiness.value.canCapture || isPreparing.value || isListening.value || isFinalizing.value) return
  isPreparing.value = true
  micStage.value = 'preparing'
  errorMessage.value = ''
  assessment.value = null
  receivedResult = false
  try {
    const stream = await requestMicrophone(
      constraints => navigator.mediaDevices.getUserMedia(constraints),
      { audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } },
    )
    if (disposed) {
      stream.getTracks().forEach(track => track.stop())
      return
    }
    mediaStream = stream
    prepareRecorder()
    isListening.value = true
    micStage.value = 'listening'
    const Recognition = recognitionConstructor.value
    if (Recognition) startRecognition(Recognition)
    else captureTimer = window.setTimeout(
      finishRecordingOnly,
      captureDurationMs(props.word, false),
    )
  } catch (error: unknown) {
    const details = typeof error === 'object' && error !== null
      ? error as { code?: string; name?: string }
      : {}
    const code = details.code || (details.name === 'NotAllowedError' ? 'not-allowed' : details.name || '')
    errorMessage.value = microphoneErrorMessage(code)
    micStage.value = 'idle'
    stopRecorder()
  } finally {
    isPreparing.value = false
  }
}

onUnmounted(() => {
  disposed = true
  clearTimer()
  recognition?.abort()
  stopRecorder()
  releaseRecordedAudio()
})
</script>

<style scoped>
.pronunciation-practice { display: grid; gap: 11px; border-top: 1px solid #dbe3ef; padding-top: 14px; }
.pronunciation-practice.compact { border: 1px solid #dbe3ef; border-radius: 12px; background: #f8fafc; padding: 12px; }
.practice-head, .listen-actions, .microphone-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.practice-head { justify-content: space-between; }
.practice-head p, .result p { margin: 5px 0 0; color: #475569; }
.practice-head span { color: #1d4ed8; font-size: 22px; font-weight: 800; }
.phonetic-line b, .mouth-cue b { display: inline-block; margin-right: 6px; color: #0f172a; }
.phonetic-line { color: #7c3aed !important; font-size: 17px; font-weight: 800; }
.mouth-cue { max-width: 720px; }
.mic-status { display: inline-flex; align-items: center; gap: 6px; color: #475569; font-size: 14px; font-weight: 700; }
.mic-status i { width: 10px; height: 10px; border-radius: 50%; background: #94a3b8; }
.mic-status.preparing i { background: #f59e0b; }
.mic-status.listening i, .mic-status.speech i { background: #ef4444; box-shadow: 0 0 0 5px rgb(239 68 68 / 15%); }
.mic-status.finished i { background: #22c55e; }
.result { border-left: 4px solid #f59e0b; background: #fffbeb; padding: 10px 12px; }
.result.correct { border-left-color: #22c55e; background: #f0fdf4; }
.self-playback { display: grid; gap: 7px; color: #334155; }
.self-playback audio { width: min(100%, 460px); height: 40px; }
.boundary { color: #64748b; font-size: 13px; line-height: 1.5; }
.boundary summary { cursor: pointer; font-weight: 750; }
.boundary p { margin: 6px 0 0; }
.pronunciation-practice :deep(.el-alert a) { margin-left: 5px; color: #1d4ed8; font-weight: 800; }
</style>
