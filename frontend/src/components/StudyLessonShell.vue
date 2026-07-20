<template>
  <section class="lesson-shell">
    <div class="lesson-progress">
      <div>
        <span>{{ currentLessonStageLabel }}</span>
        <strong>{{ progress?.current || 1 }} / {{ progress?.total || 1 }}</strong>
      </div>
      <el-progress :percentage="progress?.percentage || 0" :show-text="false" />
    </div>

    <template v-if="item.prompt_type === 'comprehension' && item.story">
      <StoryReader :story="item.story" />
      <section class="answer-panel story-question">
        <p class="eyebrow">读懂了吗？</p>
        <h2>{{ item.prompt }}</h2>
        <el-radio-group v-model="answer" class="meaning-choices" :disabled="hasFeedback">
          <el-radio-button v-for="choice in item.answer_choices || []" :key="choice.value" :value="choice.value">
            {{ choice.label || choice.value }}
          </el-radio-button>
        </el-radio-group>
        <el-button v-if="!hasFeedback" type="primary" size="large" :disabled="!answer" @click="submit">看看我读懂了吗</el-button>
        <el-button v-else-if="pendingNext" type="primary" @click="continueStudy">继续</el-button>
        <el-button v-else-if="pendingCompletion" type="primary" @click="continueStudy">完成今天的小课</el-button>
      </section>
    </template>

    <div v-else class="study-grid">
      <section class="word-panel">
        <div class="word-line">
          <ColorCodedWord
            v-if="wordVisible"
            :word="item.word"
            :segments="studyWordSegments"
            size="hero"
            :show-legend="teachingRevealed"
          />
          <span v-else class="word-mask">先听，再自己拼出来</span>
          <AudioPlayer
            v-if="item.prompt_type === 'encoding' && !wordVisible"
            :text="item.word"
            label="听单词"
            title="播放单词发音"
            type="word"
          />
          <AudioPlayer v-else-if="wordVisible" :text="item.word" label="听整词" title="播放标准发音" type="word" @finished="markGuided" />
        </div>
        <p class="meaning">中文释义：{{ item.meaning }}</p>
        <span class="practice-tag">{{ currentPracticeKindLabel }}</span>

        <SoundBoxBuilder
          v-if="item.prompt_type === 'decoding' || hasFeedback"
          :key="`${item.word}-${item.lesson_stage}`"
          :word="item.word"
          :segments="item.sound_map"
        />

        <button v-if="!teachingRevealed" class="hint-button" type="button" @click="showHint = true">
          想不起时，点这里看一个口型提示
        </button>
        <div v-if="teachingRevealed && targetSegment" class="one-cue">
          <strong>{{ targetSegment.grapheme.replace('_', '…') }}</strong>
          <span>{{ targetSegment.sound_hint }}</span>
          <small class="ipa-token" :class="{ subdued: !showIpa }">国际音标 {{ targetSegment.phoneme }}</small>
        </div>

        <details v-if="teachingRevealed" class="teacher-details">
          <summary>为什么这样拼？</summary>
          <p>{{ item.rule_summary }}</p>
          <div class="sound-map" aria-label="完整拼读拆分">
            <div v-for="(segment, index) in item.sound_map" :key="`${segment.grapheme}-${index}`" class="sound-tile" :class="segment.role">
              <strong>{{ segment.grapheme.replace('_', '…') }}</strong>
              <span class="ipa-token" :class="{ subdued: !showIpa }">{{ segment.phoneme }}</span>
              <small>{{ segment.role_label }}</small>
            </div>
          </div>
          <p class="blend-result">分块拼读：{{ item.blend_text }}</p>
          <p class="blend-result ipa-token" :class="{ subdued: !showIpa }">整词国际音标：{{ item.word_ipa }}</p>
        </details>

        <PronunciationPractice
          v-if="hasFeedback"
          :key="item.word"
          :word="item.word"
          :phoneme="item.word_ipa"
          :sound-hint="targetSegment?.sound_hint"
          compact
          @assessed="recordPronunciation"
        />
      </section>

      <section class="answer-panel">
        <p class="eyebrow">自己试一试</p>
        <h2>{{ item.prompt }}</h2>
        <el-radio-group v-if="item.prompt_type === 'decoding'" v-model="answer" class="sound-choices" :disabled="hasFeedback">
          <div v-for="(choice, index) in item.answer_choices || []" :key="choice.value" class="sound-choice" :class="{ selected: answer === choice.value }">
            <el-radio :value="choice.value">
              <strong>声音 {{ index + 1 }}</strong>
              <span class="ipa-token" :class="{ subdued: !showIpa }">国际音标 {{ choice.phoneme }}</span>
              <small>代表词 {{ choice.anchor_word }}（{{ choice.anchor_meaning }}）</small>
            </el-radio>
            <PhonemeAudio v-if="choice.sound_audio_url" :src="choice.sound_audio_url" label="听这个音" />
            <AudioPlayer v-else :text="choice.anchor_word || item.word" label="听代表词" title="播放代表词发音" />
          </div>
        </el-radio-group>
        <template v-else>
          <SoundBoxBuilder
            v-if="!hasFeedback"
            :key="`${item.word}-encoding`"
            v-model="answer"
            :word="item.word"
            :segments="item.sound_map"
            mode="encoding"
          />
          <details class="keyboard-spelling">
            <summary>我想用键盘直接拼写</summary>
            <el-input
              v-model="answer"
              size="large"
              placeholder="输入听到的单词拼写"
              :disabled="hasFeedback"
              @keyup.enter="submit"
            />
          </details>
        </template>
        <el-button v-if="!hasFeedback" type="primary" size="large" :loading="isLoading" :disabled="!answer.trim()" @click="submit">
          提交答案
        </el-button>
        <el-button v-else-if="pendingNext" type="primary" @click="continueStudy">下一步</el-button>
        <el-button v-else-if="pendingCompletion" type="primary" @click="continueStudy">完成本轮</el-button>
      </section>
    </div>

    <section v-if="feedback" class="feedback-panel" :class="feedback.category">
      <h2>{{ feedback.category === 'correct' ? '做到了！' : '只修一个小地方' }}</h2>
      <p>{{ feedback.teacher_explanation }}</p>
      <p>{{ feedback.next_step }}</p>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import ColorCodedWord from '@/components/ColorCodedWord.vue'
import PhonemeAudio from '@/components/PhonemeAudio.vue'
import PronunciationPractice from '@/components/PronunciationPractice.vue'
import SoundBoxBuilder from '@/components/SoundBoxBuilder.vue'
import StoryReader from '@/components/StoryReader.vue'
import type { SessionProgress, StudyItem, TeacherFeedback } from '@/types/phonics'
import type { StudyAnswerSubmission, StudyPronunciationEvent } from '@/types/study'
import type { PronunciationAssessment } from '@/utils/pronunciation.mjs'
import { lessonStageLabel, practiceKindLabel } from '@/utils/studyLabels'
import { buildStudyWordSegments } from '@/utils/wordSegments.mjs'

const props = defineProps<{
  item: StudyItem
  feedback: TeacherFeedback | null
  progress: SessionProgress | null
  pendingNext: boolean
  pendingCompletion: boolean
  isLoading: boolean
  showIpa: boolean
}>()

const emit = defineEmits<{
  submit: [payload: StudyAnswerSubmission]
  continue: []
  assessed: [payload: StudyPronunciationEvent]
}>()

const answer = ref('')
const showHint = ref(false)
const itemStartedAt = ref(Date.now())
const hasFeedback = computed(() => !!props.feedback)
const wordVisible = computed(() => hasFeedback.value || props.item.prompt_type === 'decoding')
const teachingRevealed = computed(() => hasFeedback.value || showHint.value || props.item.is_scaffolded)
const studyWordSegments = computed(() => buildStudyWordSegments(props.item.word, props.item.sound_map))
const targetSegment = computed(() => props.item.sound_map.find(segment => segment.grapheme === props.item.grapheme) || props.item.sound_map[0] || null)

const currentLessonStageLabel = computed(() => lessonStageLabel(props.item.lesson_stage))
const currentPracticeKindLabel = computed(() => practiceKindLabel(props.item.practice_kind))

const resetInteraction = () => {
  answer.value = ''
  showHint.value = false
  itemStartedAt.value = Date.now()
}

watch(() => props.item, resetInteraction)

const markGuided = () => { if (!hasFeedback.value) showHint.value = true }
const submit = () => {
  if (!answer.value.trim()) return
  emit('submit', {
    answer: answer.value,
    elapsedSeconds: (Date.now() - itemStartedAt.value) / 1000,
    usedHint: showHint.value,
  })
}
const continueStudy = () => {
  resetInteraction()
  emit('continue')
}
const recordPronunciation = (result: PronunciationAssessment) => {
  if (props.item.prompt_type === 'comprehension') return
  emit('assessed', { word: props.item.word, result })
}
</script>

<style scoped>
.lesson-shell { display: grid; gap: 18px; border: 1px solid #dbe3ef; border-radius: 18px; background: #fff; padding: clamp(16px, 3vw, 24px); }
.lesson-progress { display: grid; gap: 8px; }
.lesson-progress > div { display: flex; justify-content: space-between; color: #0369a1; font-weight: 800; }
.study-grid { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(280px, 0.85fr); gap: 16px; }
.word-panel, .answer-panel, .feedback-panel { display: grid; align-content: start; gap: 14px; border: 1px solid #dbe3ef; border-radius: 16px; background: #fff; padding: 18px; }
.word-line { min-height: 88px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.word-mask { color: #475569; font-size: 24px; font-weight: 800; }
.meaning { margin: 0; color: #475569; }
.practice-tag { justify-self: start; border-radius: 999px; background: #e0f2fe; color: #075985; padding: 5px 10px; font-size: 13px; font-weight: 800; }
.hint-button { justify-self: start; border: 0; background: transparent; color: #0369a1; cursor: pointer; font-weight: 700; }
.one-cue { display: grid; gap: 4px; border-left: 5px solid #f59e0b; border-radius: 10px; background: #fffbeb; padding: 12px 14px; color: #334155; }
.one-cue strong { color: #b45309; font-size: 24px; }
.one-cue small { color: #64748b; }
.teacher-details { color: #475569; }
.teacher-details summary { color: #334155; cursor: pointer; font-weight: 800; }
.sound-map { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
.sound-tile { min-width: 86px; display: grid; place-items: center; gap: 3px; border: 2px solid #94a3b8; border-radius: 10px; padding: 9px; }
.sound-tile.vowel, .sound-tile.vowel-team { border-color: #e11d48; background: #fff1f2; }
.sound-tile.consonant, .sound-tile.consonant-team { border-color: #2563eb; background: #eff6ff; }
.sound-tile.silent { background: #f1f5f9; text-decoration: line-through; }
.blend-result { font-weight: 800; color: #0f172a; }
.sound-choices, .meaning-choices { display: grid; gap: 10px; width: 100%; }
.sound-choice { min-height: 76px; display: flex; align-items: center; justify-content: space-between; gap: 10px; border: 1px solid #cbd5e1; border-radius: 12px; padding: 11px; }
.sound-choice.selected { border-color: #0284c7; background: #f0f9ff; }
.sound-choice :deep(.el-radio__label) { display: grid; gap: 3px; white-space: normal; }
.sound-choice small { color: #475569; }
.keyboard-spelling { color: #475569; }
.keyboard-spelling summary { margin-bottom: 10px; color: #0369a1; cursor: pointer; font-weight: 750; }
.story-question { background: #fffbeb; border-color: #fde68a; }
.feedback-panel { border-color: #fdba74; background: #fff7ed; }
.feedback-panel.correct { border-color: #86efac; background: #f0fdf4; }
.feedback-panel p { margin: 0; color: #475569; }
.eyebrow { margin: 0; color: #0369a1; font-weight: 800; }
h2 { margin: 0; color: #0f172a; }
.ipa-token { color: #6d28d9; font-weight: 800; }
.ipa-token.subdued { color: #64748b; font-weight: 650; }
@media (max-width: 900px) { .study-grid { grid-template-columns: 1fr; } }
</style>
