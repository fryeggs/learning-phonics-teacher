<template>
  <section class="page">
    <div class="page-header">
      <div>
        <p class="eyebrow">读音与拼写双向训练</p>
        <h1>老师带练</h1>
      </div>
      <div v-if="foundationReady" class="actions">
        <el-input-number v-model="targetCount" :min="1" :max="60" />
        <el-button type="primary" :loading="learningStore.isLoading" @click="start('teacher')">按老师计划学习</el-button>
        <el-button :loading="learningStore.isLoading" @click="start('review')">复习薄弱项</el-button>
      </div>
    </div>

    <el-alert v-if="learningStore.error" type="error" :title="learningStore.error" show-icon />

    <section v-if="foundationItem" class="foundation-panel">
      <div class="foundation-progress">
        <div>
          <p class="eyebrow">起步声音导入</p>
          <h2>第 {{ learningStore.foundationStatus!.completed_count + 1 }} / {{ learningStore.foundationStatus!.total_count }} 个音</h2>
        </div>
        <span>这一步只负责听清和模仿，不计入掌握度。</span>
      </div>
      <div class="foundation-sound">
        <strong>{{ foundationItem.grapheme }}</strong>
        <span v-if="preferences.showIpa">{{ foundationItem.phoneme }}</span>
        <PhonemeAudio
          :srcs="foundationItem.sound_audio_urls"
          label="1. 听这个音"
          title="播放已核验的真人示范音"
          @played="markFoundationHeard"
        />
      </div>
      <div class="foundation-anchor">
        <span>代表词：<b>{{ foundationItem.anchor_word }}</b>（{{ foundationItem.anchor_meaning }}）</span>
        <AudioPlayer :text="foundationItem.anchor_word" label="2. 听代表词" />
      </div>
      <div class="foundation-actions">
        <el-button :disabled="!foundationHeard || foundationRepetitions >= 3" @click="recordFoundationRepetition">
          3. 跟读 3 次（{{ foundationRepetitions }}/3）
        </el-button>
        <el-button
          type="primary"
          :loading="learningStore.isLoading"
          :disabled="!foundationHeard || foundationRepetitions < 3"
          @click="completeFoundation"
        >完成这个音</el-button>
      </div>
    </section>

    <div v-else-if="item" class="study-grid">
      <section class="word-panel">
        <div class="word-line">
          <span v-if="wordVisible" class="word">{{ item.word }}</span>
          <span v-else class="word-mask">听发音，分音素，再拼写</span>
          <AudioPlayer v-if="item.prompt_type === 'encoding' && !wordVisible" :text="item.word" title="播放单词发音" type="word" />
          <AudioPlayer v-else-if="wordVisible" :text="item.word" title="播放标准发音" type="word" @played="markGuided" />
        </div>
        <p class="meaning">中文释义：{{ item.meaning }}</p>
        <el-button v-if="!showHint && !hasFeedback" text @click="showHint = true">查看自然拼读提示</el-button>
        <div v-if="teachingRevealed" class="chips">
          <span>{{ item.grapheme }}</span>
          <span>{{ item.phoneme }}</span>
          <span>{{ item.rule_title }}</span>
        </div>
        <PronunciationPractice v-if="hasFeedback" :key="item.word" :word="item.word" @assessed="recordPronunciation" />
      </section>

      <section v-if="teachingRevealed" class="teacher-panel">
        <h2>老师讲解</h2>
        <p>{{ item.rule_summary }}</p>
        <div class="sound-map" aria-label="完整拼读拆分">
          <div v-for="segment in item.sound_map" :key="`${segment.grapheme}-${segment.phoneme}`" class="sound-tile" :class="segment.role">
            <strong>{{ segment.grapheme }}</strong>
            <span>{{ segment.phoneme }}</span>
            <small>{{ segment.role_label }}</small>
          </div>
        </div>
        <p class="blend-result">连起来读：{{ item.blend_text }}</p>
        <ol>
          <li v-for="step in item.decoding_steps" :key="step">{{ step }}</li>
        </ol>
        <p class="tip">{{ item.teacher_tip }}</p>
      </section>

      <section class="answer-panel">
        <h2>{{ item.prompt }}</h2>
        <el-radio-group v-if="item.prompt_type === 'decoding'" v-model="answer" class="sound-choices" :disabled="hasFeedback">
          <div v-for="(choice, index) in item.answer_choices || []" :key="choice.value" class="sound-choice" :class="{ selected: answer === choice.value }">
            <el-radio :value="choice.value">
              <strong>声音 {{ index + 1 }}</strong>
              <span v-if="preferences.showIpa">{{ choice.phoneme }}</span>
              <small>代表词 {{ choice.anchor_word }}（{{ choice.anchor_meaning }}）</small>
            </el-radio>
            <PhonemeAudio v-if="choice.sound_audio_url" :src="choice.sound_audio_url" label="听这个音" />
            <AudioPlayer v-else :text="choice.anchor_word" label="听代表词" title="播放代表词发音" />
          </div>
        </el-radio-group>
        <el-input v-else v-model="answer" size="large" placeholder="输入听到的单词拼写" :disabled="hasFeedback" @keyup.enter="submit" />
        <el-button v-if="!hasFeedback" type="primary" :loading="learningStore.isLoading" :disabled="!answer.trim()" @click="submit">提交答案</el-button>
        <el-button v-else-if="learningStore.pendingNextItem" type="primary" @click="continueStudy">下一题</el-button>
        <el-button v-else-if="learningStore.pendingCompletionSummary" type="primary" @click="continueStudy">完成本轮</el-button>
      </section>

      <section v-if="learningStore.lastFeedback" class="feedback-panel" :class="learningStore.lastFeedback.category">
        <h2>{{ learningStore.lastFeedback.category === 'correct' ? '回答正确' : '跟着老师再梳理一次' }}</h2>
        <p>{{ learningStore.lastFeedback.teacher_explanation }}</p>
        <p>{{ learningStore.lastFeedback.next_step }}</p>
      </section>
    </div>

    <section v-else-if="learningStore.completionSummary" class="teacher-panel">
      <h2>本轮学习完成</h2>
      <p>正确率：{{ learningStore.completionSummary.accuracy_rate }}%</p>
      <p>练习规则：{{ learningStore.completionSummary.practiced_rules.join('、') }}</p>
      <p>本轮结果只记录证据，不等于已经掌握；系统会继续安排迁移题和跨天复测。</p>
      <el-button type="primary" @click="start('teacher')">继续按老师计划学习</el-button>
    </section>

    <section v-else class="teacher-panel">
      <h2>准备开始</h2>
      <p>我会先讲规则，再安排读音与拼写练习；根据错误提供针对性引导，并通过陌生词和跨天复测确认是否真正掌握。</p>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import PhonemeAudio from '@/components/PhonemeAudio.vue'
import PronunciationPractice from '@/components/PronunciationPractice.vue'
import { useLearningStore } from '@/stores/learning'
import { usePreferencesStore } from '@/stores/preferences'
import type { PronunciationAssessment } from '@/utils/pronunciation.mjs'

const learningStore = useLearningStore()
const preferences = usePreferencesStore()
const targetCount = ref(preferences.dailyGoal)
const answer = ref('')
const showHint = ref(false)
const itemStartedAt = ref(Date.now())
const item = computed(() => learningStore.currentItem)
const foundationItem = computed(() => learningStore.foundationStatus?.next_item || null)
const foundationReady = computed(() => learningStore.foundationStatus?.is_complete === true)
const foundationHeard = ref(false)
const foundationRepetitions = ref(0)
const hasFeedback = computed(() => !!learningStore.lastFeedback)
const wordVisible = computed(() => hasFeedback.value || item.value?.prompt_type === 'decoding')
const teachingRevealed = computed(() => hasFeedback.value || showHint.value)

const markGuided = () => {
  if (!hasFeedback.value) showHint.value = true
}

const markFoundationHeard = () => {
  foundationHeard.value = true
}

const recordFoundationRepetition = () => {
  if (foundationHeard.value && foundationRepetitions.value < 3) foundationRepetitions.value += 1
}

const completeFoundation = async () => {
  if (!foundationItem.value || !foundationHeard.value || foundationRepetitions.value < 3) return
  const result = await learningStore.completeFoundationSound(
    foundationItem.value.rule_id,
    1,
    foundationRepetitions.value,
  )
  if (!result.success) return
  foundationHeard.value = false
  foundationRepetitions.value = 0
  if (learningStore.foundationStatus?.is_complete && !learningStore.hasActiveSession) {
    await learningStore.restoreStudySession()
  }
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
  if (!item.value) return
  await learningStore.recordPronunciationAttempt(item.value.word, result.transcript, result.isCorrect)
}

onMounted(async () => {
  await learningStore.loadFoundation()
  if (learningStore.foundationStatus?.is_complete && !learningStore.hasActiveSession) {
    await learningStore.restoreStudySession()
  }
})
</script>

<style scoped>
.page {
  display: grid;
  gap: 20px;
}

.page-header,
.actions,
.word-line,
.chips {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.page-header {
  justify-content: space-between;
}

.sound-map {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin: 16px 0 10px;
}

.sound-tile {
  width: 88px;
  min-height: 92px;
  border: 2px solid #64748b;
  border-radius: 8px;
  display: grid;
  place-items: center;
  padding: 8px;
  background: #fff;
}

.sound-tile strong { font-size: 26px; }
.sound-tile span { font-size: 18px; font-weight: 700; }
.sound-tile small { color: #475569; text-align: center; }
.sound-tile.vowel,
.sound-tile.vowel-team { border-color: #dc2626; background: #fff7f7; }
.sound-tile.consonant,
.sound-tile.consonant-team { border-color: #2563eb; background: #f5f9ff; }
.blend-result { font-weight: 800; color: #0f172a; }

.eyebrow {
  margin: 0;
  color: #0369a1;
  font-weight: 700;
}

h1,
h2 {
  margin: 0;
  color: #0f172a;
}

.study-grid {
  display: grid;
  grid-template-columns: minmax(280px, 0.8fr) minmax(320px, 1.2fr);
  gap: 16px;
}

.word-panel,
.teacher-panel,
.answer-panel,
.feedback-panel,
.foundation-panel {
  border: 1px solid #dbe3ef;
  border-radius: 8px;
  background: #fff;
  padding: 18px;
}

.foundation-panel {
  display: grid;
  gap: 20px;
}

.foundation-progress,
.foundation-sound,
.foundation-anchor,
.foundation-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
}

.foundation-progress > span {
  color: #475569;
}

.foundation-sound {
  justify-content: flex-start;
  min-height: 110px;
  border-block: 1px solid #dbe3ef;
  padding: 16px 0;
}

.foundation-sound > strong {
  min-width: 72px;
  color: #1d4ed8;
  font-size: 64px;
  line-height: 1;
}

.foundation-sound > span {
  color: #334155;
  font-size: 24px;
  font-weight: 700;
}

.word {
  font-size: 64px;
  font-weight: 800;
  color: #1d4ed8;
}

.word-mask {
  min-height: 77px;
  display: inline-flex;
  align-items: center;
  color: #475569;
  font-size: 22px;
  font-weight: 700;
}

.meaning,
.tip,
.teacher-panel p,
.feedback-panel p {
  color: #475569;
}

.chips span {
  border-radius: 8px;
  background: #e0f2fe;
  color: #075985;
  padding: 8px 10px;
  font-weight: 700;
}

.answer-panel {
  display: grid;
  gap: 12px;
}

.sound-choices {
  display: grid;
  gap: 10px;
  width: 100%;
}

.sound-choice {
  min-height: 78px;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  background: #fff;
}

.sound-choice.selected {
  border-color: #0284c7;
  background: #f0f9ff;
}

.sound-choice :deep(.el-radio__label) {
  display: inline-grid;
  gap: 4px;
  white-space: normal;
}

.sound-choice small {
  color: #475569;
}

.feedback-panel.correct {
  border-color: #86efac;
  background: #f0fdf4;
}

@media (max-width: 900px) {
  .study-grid {
    grid-template-columns: 1fr;
  }
}
</style>
