import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const source = (path) => readFile(new URL(path, import.meta.url), 'utf8')

test('learning API and store expose persisted-session recovery', async () => {
  const [api, store, study] = await Promise.all([
    source('../src/services/api.ts'),
    source('../src/stores/learning.ts'),
    source('../src/views/Study.vue'),
  ])

  assert.match(api, /getCurrentSession/)
  assert.match(store, /restoreStudySession/)
  assert.match(study, /onMounted/)
  assert.match(study, /restoreStudySession/)
})

test('foundation sounds gate word sessions and require guided playback', async () => {
  const [api, store, study, foundation] = await Promise.all([
    source('../src/services/api.ts'),
    source('../src/stores/learning.ts'),
    source('../src/views/Study.vue'),
    source('../src/components/FoundationSoundLesson.vue'),
  ])

  assert.match(api, /getFoundation/)
  assert.match(api, /completeFoundationSound/)
  assert.match(store, /foundationStatus/)
  assert.match(store, /loadFoundation/)
  assert.match(store, /completeFoundationSound/)
  assert.match(study, /foundationItem/)
  assert.match(study, /@assessed="recordFoundationAssessment"/)
  assert.match(foundation, /@finished="markSoundHeard"/)
  assert.match(foundation, /:disabled="!soundHeard"/)
  assert.match(foundation, /@finished="markWordHeard"/)
  assert.match(foundation, /soundHeard\.value && wordHeard\.value/)
  assert.match(foundation, /quick_blend/)
  assert.match(foundation, /WordChainBuilder/)
  assert.match(foundation, /blendReady/)
  assert.match(foundation, /blendCompleted\.value/)
  assert.match(foundation, /亲手证明你听出了这个词/)
  assert.match(foundation, /@assessed="recordAssessment"/)
  assert.match(foundation, /真实开麦/)
  assert.doesNotMatch(foundation, /@click="recordFoundationRepetition"/)
  assert.match(foundation, /完成这个音/)
  assert.match(study, /loadFoundation/)
  assert.match(study, /foundationStatus\?\.is_complete/)
})

test('foundation word chain changes one sound and hides the target until success', async () => {
  const [wordChain, foundation, store, api] = await Promise.all([
    source('../src/components/WordChainBuilder.vue'),
    source('../src/components/FoundationSoundLesson.vue'),
    source('../src/stores/learning.ts'),
    source('../src/services/api.ts'),
  ])

  assert.match(wordChain, /只换一个声音/)
  assert.match(wordChain, /changed_index/)
  assert.match(wordChain, /答案先藏起来/)
  assert.match(wordChain, /emit\('completed', completed\.value\)/)
  assert.match(foundation, /item\.quick_blend\.word_chain/)
  assert.match(foundation, /spellingAnswer/)
  assert.match(store, /blend_completed: blendCompleted/)
  assert.match(api, /blend_completed: boolean/)
})

test('diagnostic collects a child stage before selecting questions', async () => {
  const [diagnostic, api] = await Promise.all([
    source('../src/views/Diagnostic.vue'),
    source('../src/services/api.ts'),
  ])

  assert.match(diagnostic, /learnerStage/)
  assert.match(diagnostic, /英语接触程度/)
  assert.match(api, /learner_stage/)
})

test('daily practice goal is migrated and drives dashboard and session size', async () => {
  const [preferences, settings, dashboard, study, api] = await Promise.all([
    source('../src/stores/preferences.ts'),
    source('../src/views/Settings.vue'),
    source('../src/views/Dashboard.vue'),
    source('../src/views/Study.vue'),
    source('../src/services/api.ts'),
  ])

  assert.match(preferences, /dailyGoal/)
  assert.match(preferences, /saved\.dailyMinutes/)
  assert.match(settings, /每日练习题数/)
  assert.match(dashboard, /preferences\.dailyGoal/)
  assert.match(study, /preferences\.dailyGoal/)
  assert.match(api, /daily_goal/)
})

test('pronunciation assessment is submitted as non-mastery evidence', async () => {
  const [api, store, study, dashboard] = await Promise.all([
    source('../src/services/api.ts'),
    source('../src/stores/learning.ts'),
    source('../src/views/Study.vue'),
    source('../src/views/Dashboard.vue'),
  ])

  assert.match(api, /recordPronunciationAttempt/)
  assert.match(store, /recordPronunciationAttempt/)
  assert.match(study, /@assessed="recordPronunciation"/)
  assert.match(dashboard, /跟读练习/)
  assert.match(dashboard, /pronunciation/)
})

test('decoding uses playable sound choices while encoding supports child-friendly tiles and typing', async () => {
  const [types, lesson, audio, phonemeAudio] = await Promise.all([
    source('../src/types/phonics.ts'),
    source('../src/components/StudyLessonShell.vue'),
    source('../src/components/AudioPlayer.vue'),
    source('../src/components/PhonemeAudio.vue'),
  ])

  assert.match(types, /answer_choices/)
  assert.match(lesson, /item\.prompt_type === 'decoding'/)
  assert.match(lesson, /item\.answer_choices/)
  assert.match(lesson, /PhonemeAudio/)
  assert.match(lesson, /听代表词/)
  assert.match(lesson, /听到的单词拼写/)
  assert.match(lesson, /mode="encoding"/)
  assert.match(lesson, /v-model="answer"/)
  assert.match(lesson, /我想用键盘直接拼写/)
  assert.match(lesson, /@finished="markGuided"/)
  assert.doesNotMatch(lesson, /label="听这个音" @played="markGuided"/)
  assert.doesNotMatch(lesson, /label="听代表词"[^>]*@played="markGuided"/)
  assert.match(audio, /emit\('played'\)/)
  assert.match(phonemeAudio, /emit\('played'\)/)
  assert.doesNotMatch(lesson, /输入这个字母组合的读音/)
})
