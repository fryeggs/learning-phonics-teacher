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

    <el-alert v-if="learningStore.error" type="error" :title="learningStore.error" show-icon />

    <FoundationSoundLesson
      v-if="foundationItem"
      :key="foundationItem.rule_id"
      :item="foundationItem"
      :completed-count="learningStore.foundationStatus!.completed_count"
      :total-count="learningStore.foundationStatus!.total_count"
      :is-loading="learningStore.isLoading"
      :show-ipa="preferences.showIpa"
      @assessed="recordFoundationAssessment"
      @complete="completeFoundation"
    />

    <section v-else-if="!pageReady" class="ready-card loading-card" aria-live="polite">
      <h2>正在准备今天的小课…</h2>
      <p>正在读取你的起步音和上次学习进度。</p>
    </section>

    <StudyLessonShell
      v-else-if="item"
      :key="learningStore.currentSession?.session_id || 'session'"
      :item="item"
      :feedback="learningStore.lastFeedback"
      :progress="learningStore.sessionProgress"
      :pending-next="!!learningStore.pendingNextItem"
      :pending-completion="!!learningStore.pendingCompletionSummary"
      :is-loading="learningStore.isLoading"
      :show-ipa="preferences.showIpa"
      @submit="submit"
      @continue="learningStore.continueSession"
      @assessed="recordPronunciation"
    />

    <StudyCompletionCard
      v-else-if="learningStore.completionSummary"
      :summary="learningStore.completionSummary"
      @restart="start('teacher')"
    />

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
import { computed, onMounted, ref } from 'vue'
import FoundationSoundLesson from '@/components/FoundationSoundLesson.vue'
import StudyCompletionCard from '@/components/StudyCompletionCard.vue'
import StudyLessonShell from '@/components/StudyLessonShell.vue'
import { useLearningStore } from '@/stores/learning'
import { usePreferencesStore } from '@/stores/preferences'
import type { FoundationLessonCompletion, StudyAnswerSubmission, StudyPronunciationEvent } from '@/types/study'

const learningStore = useLearningStore()
const preferences = usePreferencesStore()
const targetCount = ref(Math.max(4, Math.min(10, preferences.dailyGoal)))
const item = computed(() => learningStore.currentItem)
const foundationItem = computed(() => learningStore.foundationStatus?.next_item || null)
const foundationReady = computed(() => learningStore.foundationStatus?.is_complete === true)
const pageReady = ref(false)

const recordFoundationAssessment = async ({ word, result }: StudyPronunciationEvent) => {
  await learningStore.recordPronunciationAttempt(word, result.transcript, result.isCorrect)
}

const completeFoundation = async ({ ruleId, repetitions, blendCompleted }: FoundationLessonCompletion) => {
  const result = await learningStore.completeFoundationSound(ruleId, 1, repetitions, blendCompleted)
  if (!result.success) return
  if (learningStore.foundationStatus?.is_complete && !learningStore.hasActiveSession) await learningStore.restoreStudySession()
}

const start = async (mode: string) => {
  await learningStore.startStudySession(mode, targetCount.value)
}

const submit = async ({ answer, elapsedSeconds, usedHint }: StudyAnswerSubmission) => {
  await learningStore.submitAnswer(answer, elapsedSeconds, usedHint)
}

const recordPronunciation = async ({ word, result }: StudyPronunciationEvent) => {
  await learningStore.recordPronunciationAttempt(word, result.transcript, result.isCorrect)
}

onMounted(async () => {
  try {
    await learningStore.loadFoundation()
    if (learningStore.foundationStatus?.is_complete && !learningStore.hasActiveSession) await learningStore.restoreStudySession()
  } finally {
    pageReady.value = true
  }
})
</script>

<style scoped>
.page { display: grid; gap: 20px; }
.page-header, .actions { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.page-header { justify-content: space-between; }
.eyebrow { margin: 0; color: #0369a1; font-weight: 800; }
h1, h2 { margin: 0; color: #0f172a; }
.ready-card { display: grid; gap: 18px; border: 1px solid #dbe3ef; border-radius: 18px; background: #fff; padding: clamp(16px, 3vw, 24px); }
.loading-card { min-height: 160px; place-content: center; }
.mission-steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.mission-steps span { border-radius: 12px; background: #eff6ff; color: #1d4ed8; padding: 12px; text-align: center; font-weight: 800; }
.ready-card p { margin: 0; color: #475569; }
@media (max-width: 900px) { .mission-steps { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 560px) { .page-header { align-items: flex-start; } }
</style>
