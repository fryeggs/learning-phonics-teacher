<template>
  <section class="foundation-panel">
    <div class="foundation-progress">
      <div>
        <p class="eyebrow">先认识 8 个起步音</p>
        <h2>第 {{ completedCount + 1 }} / {{ totalCount }} 个音</h2>
      </div>
      <span>这一步只负责听清和模仿，不计入掌握度。</span>
    </div>
    <div class="foundation-sound">
      <strong>{{ item.grapheme }}</strong>
      <span class="ipa-token" :class="{ subdued: !showIpa }">
        <small>国际音标</small>{{ item.phoneme }}
      </span>
      <PhonemeAudio
        :srcs="item.sound_audio_urls"
        label="1. 听这个音"
        title="播放已核验的真人示范音"
        @finished="markSoundHeard"
      />
    </div>
    <p class="foundation-hint"><b>口型小提示：</b>{{ item.sound_hint }}</p>
    <div class="foundation-anchor">
      <span>
        {{ item.quick_blend ? '马上拼一个词' : '听辨例词' }}：
        <b v-if="!item.quick_blend || !wordHeard || blendCompleted">{{ practiceWord }}</b>
        <b v-else class="covered-word">答案已盖住</b>
        （{{ practiceMeaning }}）
      </span>
      <AudioPlayer
        :text="practiceWord"
        :label="item.quick_blend ? '2. 听拼读词' : '2. 听例词'"
        :disabled="!soundHeard"
        @finished="markWordHeard"
      />
    </div>
    <div v-if="item.quick_blend" class="quick-blend">
      <template v-if="!wordHeard">
        <span>先看老师示范：新音放进已学字母，就能读出一个真单词。</span>
        <ColorCodedWord :word="practiceWord" :segments="wordSegments" size="heading" />
        <small class="ipa-token" :class="{ subdued: !showIpa }">整词国际音标 {{ item.quick_blend.word_ipa }}</small>
      </template>
      <template v-else>
        <span class="hands-on-title">3. 盖住答案，亲手证明你听出了这个词</span>
        <WordChainBuilder
          v-if="item.quick_blend.word_chain"
          :target-word="practiceWord"
          :target-segments="item.quick_blend.grapheme_segments"
          :chain="item.quick_blend.word_chain"
          @completed="blendCompleted = $event"
        />
        <SoundBoxBuilder
          v-else
          v-model="spellingAnswer"
          :word="practiceWord"
          :segments="item.quick_blend.sound_map"
          mode="encoding"
        />
        <p v-if="blendCompleted && !item.quick_blend.word_chain" class="blend-success" role="status">
          拼对了！{{ practiceWord }} 有 {{ item.quick_blend.grapheme_segments.length }} 个声音格。
        </p>
      </template>
    </div>
    <PronunciationPractice
      v-if="heard && blendReady"
      :key="item.rule_id"
      :word="practiceWord"
      :phoneme="item.quick_blend?.word_ipa || item.phoneme"
      :sound-hint="item.sound_hint"
      :title="item.quick_blend ? '4. 开麦跟读' : '3. 开麦跟读'"
      start-label="开麦跟读"
      :show-reference-audio="false"
      :show-cues="false"
      :required-correct="2"
      compact
      @assessed="recordAssessment"
    />
    <div class="foundation-actions">
      <span class="foundation-count">
        真实开麦 {{ repetitions }}/3 次；浏览器听懂 {{ recognized }} 次
      </span>
      <el-button
        type="primary"
        :loading="isLoading"
        :disabled="!heard || !blendReady || repetitions < 3"
        @click="requestCompletion"
      >完成这个音</el-button>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import ColorCodedWord from '@/components/ColorCodedWord.vue'
import PhonemeAudio from '@/components/PhonemeAudio.vue'
import PronunciationPractice from '@/components/PronunciationPractice.vue'
import SoundBoxBuilder from '@/components/SoundBoxBuilder.vue'
import WordChainBuilder from '@/components/WordChainBuilder.vue'
import type { FoundationSoundItem } from '@/types/phonics'
import type { FoundationLessonCompletion, StudyPronunciationEvent } from '@/types/study'
import type { PronunciationAssessment } from '@/utils/pronunciation.mjs'
import { buildStudyWordSegments } from '@/utils/wordSegments.mjs'

const props = defineProps<{
  item: FoundationSoundItem
  completedCount: number
  totalCount: number
  isLoading: boolean
  showIpa: boolean
}>()

const emit = defineEmits<{
  assessed: [payload: StudyPronunciationEvent]
  complete: [payload: FoundationLessonCompletion]
}>()

const soundHeard = ref(false)
const wordHeard = ref(false)
const repetitions = ref(0)
const recognized = ref(0)
const blendCompleted = ref(false)
const spellingAnswer = ref('')
const heard = computed(() => soundHeard.value && wordHeard.value)
const practiceWord = computed(() => props.item.quick_blend?.word || props.item.anchor_word)
const practiceMeaning = computed(() => props.item.quick_blend?.meaning || props.item.anchor_meaning)
const wordSegments = computed(() => {
  const quickBlend = props.item.quick_blend
  return quickBlend ? buildStudyWordSegments(quickBlend.word, quickBlend.sound_map) : []
})
const blendReady = computed(() => !props.item.quick_blend || blendCompleted.value)

const markSoundHeard = () => { soundHeard.value = true }
const markWordHeard = () => {
  if (!wordHeard.value) {
    blendCompleted.value = false
    spellingAnswer.value = ''
  }
  wordHeard.value = true
}

watch(spellingAnswer, value => {
  blendCompleted.value = value === practiceWord.value
})

const recordAssessment = (result: PronunciationAssessment) => {
  if (!heard.value || !blendReady.value || repetitions.value >= 3) return
  repetitions.value += 1
  if (result.isCorrect) recognized.value += 1
  emit('assessed', { word: practiceWord.value, result })
}

const requestCompletion = () => {
  if (!heard.value || !blendReady.value || repetitions.value < 3) return
  emit('complete', {
    ruleId: props.item.rule_id,
    repetitions: repetitions.value,
    blendCompleted: blendCompleted.value,
  })
}
</script>

<style scoped>
.foundation-panel { display: grid; gap: 18px; border: 1px solid #dbe3ef; border-radius: 18px; background: #fff; padding: clamp(16px, 3vw, 24px); }
.foundation-progress, .foundation-sound, .foundation-anchor, .foundation-actions { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.foundation-progress, .foundation-anchor, .foundation-actions { justify-content: space-between; }
.eyebrow { margin: 0; color: #0369a1; font-weight: 800; }
h2 { margin: 0; color: #0f172a; }
.foundation-sound { min-height: 100px; border-block: 1px solid #dbe3ef; padding: 14px 0; }
.foundation-sound > strong { min-width: 70px; color: #1d4ed8; font-size: 64px; }
.foundation-sound > span { font-size: 24px; font-weight: 800; }
.foundation-sound .ipa-token { display: grid; gap: 2px; color: #6d28d9; }
.foundation-sound .ipa-token small { color: #64748b; font-size: 12px; }
.ipa-token { color: #6d28d9; font-weight: 800; }
.ipa-token.subdued { color: #64748b; font-weight: 650; }
.foundation-count { color: #334155; font-weight: 800; }
.foundation-hint { border-left: 5px solid #f59e0b; border-radius: 10px; background: #fffbeb; padding: 12px 14px; color: #334155; }
.covered-word { display: inline-block; border-radius: 8px; background: #e2e8f0; color: #475569; padding: 3px 8px; font-size: 13px; }
.hands-on-title { color: #5b21b6; font-weight: 850; }
.blend-success { margin: 0; border-radius: 10px; background: #dcfce7; color: #166534; padding: 10px 12px; font-weight: 750; }
.quick-blend { display: grid; justify-items: start; gap: 7px; border: 1px solid #bfdbfe; border-radius: 12px; background: #eff6ff; padding: 12px 14px; color: #334155; }
.quick-blend > span { font-weight: 750; }
</style>
