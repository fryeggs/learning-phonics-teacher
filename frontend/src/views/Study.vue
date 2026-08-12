<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">今天的 8 分钟任务</p>
        <h1>听音 → 拼词 → 读故事</h1>
      </div>
      <div v-if="foundationReady" class="actions">
        <el-button type="primary" size="large" :loading="learningStore.isLoading" @click="start('teacher')">
          开始今天的小课
        </el-button>
        <el-button :loading="learningStore.isLoading" @click="start('review')">只复习薄弱项</el-button>
      </div>
    </div>

    <div v-if="learningStore.error" class="load-error">
      <el-alert type="error" :title="learningStore.error" show-icon :closable="false" />
      <el-button :loading="learningStore.isLoading" @click="loadPage">重新加载</el-button>
    </div>

    <section v-if="foundationItem" class="foundation-panel">
      <div class="foundation-progress">
        <div>
          <p class="eyebrow">先认识 8 个起步音</p>
          <h2>第 {{ learningStore.foundationStatus!.completed_count + 1 }} / {{ learningStore.foundationStatus!.total_count }} 个音</h2>
        </div>
        <span>这一步只负责听清和模仿，不计入掌握度。</span>
      </div>
      <div class="foundation-sound">
        <strong>{{ foundationItem.grapheme }}</strong>
        <span class="ipa-token" :class="{ subdued: !preferences.showIpa }">
          <small>国际音标</small>{{ foundationItem.phoneme }}
        </span>
        <PhonemeAudio
          :srcs="foundationItem.sound_audio_urls"
          label="1. 听这个音"
          title="播放已核验的真人示范音"
          @finished="markFoundationSoundHeard"
        />
      </div>
      <p class="foundation-hint"><b>口型小提示：</b>{{ foundationItem.sound_hint }}</p>
      <div class="foundation-anchor">
        <span>
          {{ foundationItem.quick_blend ? '马上拼一个词' : '听辨例词' }}：
          <b v-if="!foundationItem.quick_blend || !foundationWordHeard || foundationBlendCompleted">{{ foundationPracticeWord }}</b>
          <b v-else class="covered-word">答案已盖住</b>
          （{{ foundationPracticeMeaning }}）
        </span>
        <AudioPlayer
          :text="foundationPracticeWord"
          :label="foundationItem.quick_blend ? '2. 听拼读词' : '2. 听例词'"
          :disabled="!foundationSoundHeard"
          @finished="markFoundationWordHeard"
        />
      </div>
      <div v-if="foundationItem.quick_blend" class="quick-blend">
        <template v-if="!foundationWordHeard">
          <span>先看老师示范：新音放进已学字母，就能读出一个真单词。</span>
          <ColorCodedWord :word="foundationPracticeWord" :segments="foundationWordSegments" size="heading" />
          <small class="ipa-token" :class="{ subdued: !preferences.showIpa }">整词国际音标 {{ foundationItem.quick_blend.word_ipa }}</small>
        </template>
        <template v-else>
          <span class="hands-on-title">3. 盖住答案，亲手证明你听出了这个词</span>
          <WordChainBuilder
            v-if="foundationItem.quick_blend.word_chain"
            :target-word="foundationPracticeWord"
            :target-segments="foundationItem.quick_blend.grapheme_segments"
            :chain="foundationItem.quick_blend.word_chain"
            @completed="foundationBlendCompleted = $event"
          />
          <SoundBoxBuilder
            v-else
            v-model="foundationSpellingAnswer"
            :word="foundationPracticeWord"
            :segments="foundationItem.quick_blend.sound_map"
            mode="encoding"
          />
          <p v-if="foundationBlendCompleted && !foundationItem.quick_blend.word_chain" class="blend-success" role="status">
            拼对了！{{ foundationPracticeWord }} 有 {{ foundationItem.quick_blend.grapheme_segments.length }} 个声音格。
          </p>
        </template>
      </div>
      <PronunciationPractice
        v-if="foundationHeard && foundationBlendReady"
        :key="foundationItem.rule_id"
        :word="foundationPracticeWord"
        :phoneme="foundationItem.quick_blend?.word_ipa || foundationItem.phoneme"
        :sound-hint="foundationItem.sound_hint"
        :title="foundationItem.quick_blend ? '4. 开麦跟读' : '3. 开麦跟读'"
        start-label="开麦跟读"
        :show-reference-audio="false"
        :show-cues="false"
        :required-correct="2"
        compact
        @assessed="recordFoundationAssessment"
      />
      <div class="foundation-actions">
        <span class="foundation-count">
          真实开麦 {{ foundationRepetitions }}/3 次；浏览器听懂 {{ foundationRecognized }} 次
        </span>
        <el-button
          type="primary"
          :loading="learningStore.isLoading"
          :disabled="!foundationHeard || !foundationBlendReady || foundationRepetitions < 3"
          @click="completeFoundation"
        >完成这个音</el-button>
      </div>
    </section>

    <section v-else-if="!pageReady" class="ready-card loading-card" aria-live="polite">
      <h2>正在准备今天的小课…</h2>
      <p>正在读取你的起步音和上次学习进度。</p>
    </section>

    <section v-else-if="item" class="lesson-shell">
      <div class="lesson-progress">
        <div>
          <span>{{ lessonStageLabel }}</span>
          <strong>{{ learningStore.sessionProgress?.current || 1 }} / {{ learningStore.sessionProgress?.total || 1 }}</strong>
        </div>
        <el-progress :percentage="learningStore.sessionProgress?.percentage || 0" :show-text="false" />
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
          <el-button v-else-if="learningStore.pendingNextItem" type="primary" @click="continueStudy">继续</el-button>
          <el-button v-else-if="learningStore.pendingCompletionSummary" type="primary" @click="continueStudy">完成今天的小课</el-button>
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
          <span class="practice-tag">{{ practiceKindLabel }}</span>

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
            <small class="ipa-token" :class="{ subdued: !preferences.showIpa }">国际音标 {{ targetSegment.phoneme }}</small>
          </div>

          <details v-if="teachingRevealed" class="teacher-details">
            <summary>为什么这样拼？</summary>
            <p>{{ item.rule_summary }}</p>
            <div class="sound-map" aria-label="完整拼读拆分">
              <div v-for="(segment, index) in item.sound_map" :key="`${segment.grapheme}-${index}`" class="sound-tile" :class="segment.role">
                <strong>{{ segment.grapheme.replace('_', '…') }}</strong>
                <span class="ipa-token" :class="{ subdued: !preferences.showIpa }">{{ segment.phoneme }}</span>
                <small>{{ segment.role_label }}</small>
              </div>
            </div>
            <p class="blend-result">分块拼读：{{ item.blend_text }}</p>
            <p class="blend-result ipa-token" :class="{ subdued: !preferences.showIpa }">整词国际音标：{{ item.word_ipa }}</p>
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
                <span class="ipa-token" :class="{ subdued: !preferences.showIpa }">国际音标 {{ choice.phoneme }}</span>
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
          <el-button v-if="!hasFeedback" type="primary" size="large" :loading="learningStore.isLoading" :disabled="!answer.trim()" @click="submit">
            提交答案
          </el-button>
          <el-button v-else-if="learningStore.pendingNextItem" type="primary" @click="continueStudy">下一步</el-button>
          <el-button v-else-if="learningStore.pendingCompletionSummary" type="primary" @click="continueStudy">完成本轮</el-button>
        </section>
      </div>

      <section v-if="learningStore.lastFeedback" class="feedback-panel" :class="learningStore.lastFeedback.category">
        <h2>{{ learningStore.lastFeedback.category === 'correct' ? '做到了！' : '只修一个小地方' }}</h2>
        <p>{{ learningStore.lastFeedback.teacher_explanation }}</p>
        <p>{{ learningStore.lastFeedback.next_step }}</p>
      </section>
    </section>

    <section v-else-if="learningStore.completionSummary" class="completion-card">
      <div class="reward-leaf">🌿</div>
      <div>
        <p class="eyebrow">单词花园长出一片新叶子</p>
        <h2>今天的小课完成了</h2>
        <p>
          完成 {{ learningStore.completionSummary.total_items }} 个学习步骤；
          独立作答正确率 {{ learningStore.completionSummary.independent_accuracy_rate }}%
          （{{ learningStore.completionSummary.independent_correct_answers }}/{{ learningStore.completionSummary.independent_items }}）。
        </p>
        <div v-if="learningStore.completionSummary.repair_attempted" class="repair-summary" aria-live="polite">
          <strong>错题回访</strong>
          <span v-if="learningStore.completionSummary.repaired_errors" class="repair-passed">
            撤掉提示、换一个词后，独立答对 {{ learningStore.completionSummary.repaired_errors }} 个声音规则。
          </span>
          <span v-if="learningStore.completionSummary.unresolved_errors" class="repair-pending">
            还有 {{ learningStore.completionSummary.unresolved_errors }} 个没有独立通过，已放进下次优先复习。
          </span>
        </div>
        <p>同词引导重做只算练习，不会冒充独立掌握。</p>
      </div>
      <el-button type="primary" @click="start('teacher')">再学一小课</el-button>
    </section>

    <section v-else class="ready-card">
      <div class="mission-steps">
        <span>1 复习旧音</span><span>2 拼读和拼写</span><span>3 读微故事</span><span>4 说出意思</span>
      </div>
      <h2>准备好就开始</h2>
      <p>每次只学一点，卡住时只帮助一个音块。</p>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import ColorCodedWord from '@/components/ColorCodedWord.vue'
import PhonemeAudio from '@/components/PhonemeAudio.vue'
import PronunciationPractice from '@/components/PronunciationPractice.vue'
import SoundBoxBuilder from '@/components/SoundBoxBuilder.vue'
import StoryReader from '@/components/StoryReader.vue'
import WordChainBuilder from '@/components/WordChainBuilder.vue'
import { useLearningStore } from '@/stores/learning'
import { usePreferencesStore } from '@/stores/preferences'
import type { PronunciationAssessment } from '@/utils/pronunciation.mjs'
import { buildStudyWordSegments } from '@/utils/wordSegments.mjs'

const learningStore = useLearningStore()
const preferences = usePreferencesStore()
const targetCount = ref(Math.max(4, Math.min(10, preferences.dailyGoal)))
const answer = ref('')
const showHint = ref(false)
const itemStartedAt = ref(Date.now())
const item = computed(() => learningStore.currentItem)
const foundationItem = computed(() => learningStore.foundationStatus?.next_item || null)
const foundationReady = computed(() => learningStore.foundationStatus?.is_complete === true)
const pageReady = ref(false)
const foundationSoundHeard = ref(false)
const foundationWordHeard = ref(false)
const foundationHeard = computed(() => foundationSoundHeard.value && foundationWordHeard.value)
const foundationPracticeWord = computed(() => foundationItem.value?.quick_blend?.word || foundationItem.value?.anchor_word || '')
const foundationPracticeMeaning = computed(() => foundationItem.value?.quick_blend?.meaning || foundationItem.value?.anchor_meaning || '')
const foundationWordSegments = computed(() => {
  const quickBlend = foundationItem.value?.quick_blend
  return quickBlend ? buildStudyWordSegments(quickBlend.word, quickBlend.sound_map) : []
})
const foundationRepetitions = ref(0)
const foundationRecognized = ref(0)
const foundationBlendCompleted = ref(false)
const foundationSpellingAnswer = ref('')
const foundationBlendReady = computed(() => !foundationItem.value?.quick_blend || foundationBlendCompleted.value)
const hasFeedback = computed(() => !!learningStore.lastFeedback)
const wordVisible = computed(() => hasFeedback.value || item.value?.prompt_type === 'decoding')
const teachingRevealed = computed(() => hasFeedback.value || showHint.value || item.value?.is_scaffolded === true)
const studyWordSegments = computed(() => item.value ? buildStudyWordSegments(item.value.word, item.value.sound_map) : [])
const targetSegment = computed(() => item.value?.sound_map.find(segment => segment.grapheme === item.value?.grapheme) || item.value?.sound_map[0] || null)

const stageLabels: Record<string, string> = {
  warm_up: '热身：想起旧音', sound_build: '新音：摆进音素格', word_work: '练习：读词和拼写',
  transfer: '迁移：换一个词试试', repair: '回教：只修一个音块', repair_check: '回访：撤提示换词独立做', story: '应用：读微故事',
}
const practiceLabels: Record<string, string> = { recall: '旧知识回忆', focus: '今天的重点', transfer: '换词迁移', repair: '老师引导重试', repair_check: '本课出口复测', practice: '独立练习' }
const lessonStageLabel = computed(() => stageLabels[item.value?.lesson_stage || ''] || '自然拼读小课')
const practiceKindLabel = computed(() => practiceLabels[item.value?.practice_kind || ''] || '自然拼读练习')

const markGuided = () => { if (!hasFeedback.value) showHint.value = true }
const markFoundationSoundHeard = () => { foundationSoundHeard.value = true }
const markFoundationWordHeard = () => {
  if (!foundationWordHeard.value) {
    foundationBlendCompleted.value = false
    foundationSpellingAnswer.value = ''
  }
  foundationWordHeard.value = true
}
watch(foundationSpellingAnswer, value => {
  foundationBlendCompleted.value = value === foundationPracticeWord.value
})
const recordFoundationAssessment = async (result: PronunciationAssessment) => {
  if (!foundationItem.value || !foundationHeard.value || !foundationBlendReady.value || foundationRepetitions.value >= 3) return
  foundationRepetitions.value += 1
  if (result.isCorrect) foundationRecognized.value += 1
  await learningStore.recordPronunciationAttempt(
    foundationPracticeWord.value,
    result.transcript,
    result.isCorrect,
  )
}

const completeFoundation = async () => {
  if (!foundationItem.value || !foundationHeard.value || !foundationBlendReady.value || foundationRepetitions.value < 3) return
  const result = await learningStore.completeFoundationSound(
    foundationItem.value.rule_id,
    1,
    foundationRepetitions.value,
    foundationBlendCompleted.value,
  )
  if (!result.success) return
  foundationSoundHeard.value = false
  foundationWordHeard.value = false
  foundationRepetitions.value = 0
  foundationRecognized.value = 0
  foundationBlendCompleted.value = false
  foundationSpellingAnswer.value = ''
  if (learningStore.foundationStatus?.is_complete && !learningStore.hasActiveSession) await learningStore.restoreStudySession()
}

const start = async (mode: string) => {
  answer.value = ''
  showHint.value = false
  await learningStore.startStudySession(mode, targetCount.value)
  itemStartedAt.value = Date.now()
}

const submit = async () => {
  if (!answer.value.trim()) return
  await learningStore.submitAnswer(answer.value, (Date.now() - itemStartedAt.value) / 1000, showHint.value)
}

const continueStudy = () => {
  learningStore.continueSession()
  answer.value = ''
  showHint.value = false
  itemStartedAt.value = Date.now()
}

const recordPronunciation = async (result: PronunciationAssessment) => {
  if (!item.value || item.value.prompt_type === 'comprehension') return
  await learningStore.recordPronunciationAttempt(item.value.word, result.transcript, result.isCorrect)
}

const loadPage = async () => {
  learningStore.clearError()
  pageReady.value = false
  try {
    const result = await learningStore.loadFoundation()
    if (result.success && learningStore.foundationStatus?.is_complete && !learningStore.hasActiveSession) {
      await learningStore.restoreStudySession()
    }
  } finally {
    pageReady.value = true
  }
}

onMounted(loadPage)
</script>

<style scoped>
.page { display: grid; gap: 20px; }
.page-header, .actions, .word-line, .foundation-progress, .foundation-sound, .foundation-anchor, .foundation-actions { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.page-header, .foundation-progress, .foundation-anchor, .foundation-actions { justify-content: space-between; }
.eyebrow { margin: 0; color: #0369a1; font-weight: 800; }
h1, h2 { margin: 0; color: #0f172a; }
.foundation-panel, .lesson-shell, .ready-card, .completion-card { border: 1px solid #dbe3ef; border-radius: 18px; background: #fff; padding: clamp(16px, 3vw, 24px); }
.foundation-panel, .lesson-shell, .ready-card { display: grid; gap: 18px; }
.foundation-sound { min-height: 100px; border-block: 1px solid #dbe3ef; padding: 14px 0; }
.foundation-sound > strong { min-width: 70px; color: #1d4ed8; font-size: 64px; }
.foundation-sound > span { font-size: 24px; font-weight: 800; }
.foundation-sound .ipa-token { display: grid; gap: 2px; color: #6d28d9; }
.foundation-sound .ipa-token small { color: #64748b; font-size: 12px; }
.ipa-token { color: #6d28d9; font-weight: 800; }
.ipa-token.subdued { color: #64748b; font-weight: 650; }
.foundation-count { color: #334155; font-weight: 800; }
.foundation-hint, .one-cue { border-left: 5px solid #f59e0b; border-radius: 10px; background: #fffbeb; padding: 12px 14px; color: #334155; }
.covered-word { display: inline-block; border-radius: 8px; background: #e2e8f0; color: #475569; padding: 3px 8px; font-size: 13px; }
.hands-on-title { color: #5b21b6; font-weight: 850; }
.blend-success { margin: 0; border-radius: 10px; background: #dcfce7; color: #166534; padding: 10px 12px; font-weight: 750; }
.quick-blend { display: grid; justify-items: start; gap: 7px; border: 1px solid #bfdbfe; border-radius: 12px; background: #eff6ff; padding: 12px 14px; color: #334155; }
.quick-blend > span { font-weight: 750; }
.loading-card { min-height: 160px; place-content: center; }
.lesson-progress { display: grid; gap: 8px; }
.lesson-progress > div { display: flex; justify-content: space-between; color: #0369a1; font-weight: 800; }
.study-grid { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(280px, 0.85fr); gap: 16px; }
.word-panel, .answer-panel, .feedback-panel { display: grid; align-content: start; gap: 14px; border: 1px solid #dbe3ef; border-radius: 16px; background: #fff; padding: 18px; }
.word-line { min-height: 88px; }
.word-mask { color: #475569; font-size: 24px; font-weight: 800; }
.meaning { margin: 0; color: #475569; }
.practice-tag { justify-self: start; border-radius: 999px; background: #e0f2fe; color: #075985; padding: 5px 10px; font-size: 13px; font-weight: 800; }
.hint-button { justify-self: start; border: 0; background: transparent; color: #0369a1; cursor: pointer; font-weight: 700; }
.one-cue { display: grid; gap: 4px; }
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
.mission-steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.mission-steps span { border-radius: 12px; background: #eff6ff; color: #1d4ed8; padding: 12px; text-align: center; font-weight: 800; }
.ready-card p, .completion-card p { margin: 0; color: #475569; }
.completion-card { display: flex; align-items: center; gap: 18px; }
.completion-card > div:nth-child(2) { display: grid; flex: 1; gap: 7px; }
.repair-summary { display: grid; gap: 5px; border-radius: 12px; background: #f8fafc; padding: 11px 13px; }
.repair-summary strong { color: #0f172a; }
.repair-passed { color: #166534; font-weight: 750; }
.repair-pending { color: #9a3412; font-weight: 750; }
.reward-leaf { font-size: 54px; }
@media (max-width: 900px) { .study-grid { grid-template-columns: 1fr; } .mission-steps { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 560px) { .completion-card { align-items: flex-start; flex-direction: column; } .page-header { align-items: flex-start; } }
</style>
