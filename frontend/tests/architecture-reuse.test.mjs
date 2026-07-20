import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

import { apiErrorMessage } from '../src/utils/apiError.ts'

test('shared API error extraction preserves backend detail and safe fallback behavior', () => {
  assert.equal(apiErrorMessage({ response: { data: { detail: '账号已停用' } } }, '失败'), '账号已停用')
  assert.equal(apiErrorMessage({ response: { data: { detail: '' } } }, '失败'), '失败')
  assert.equal(apiErrorMessage(new Error('private diagnostic'), '对外提示'), '对外提示')
  assert.equal(apiErrorMessage(null, '失败'), '失败')
})

test('all account entry routes reuse one responsive auth shell', async () => {
  const viewPaths = ['Login.vue', 'Register.vue', 'ForgotPassword.vue', 'ResetPassword.vue']
  const [shell, ...views] = await Promise.all([
    readFile(new URL('../src/components/AuthShell.vue', import.meta.url), 'utf8'),
    ...viewPaths.map((name) => readFile(new URL(`../src/views/${name}`, import.meta.url), 'utf8')),
  ])

  assert.match(shell, /<slot \/>/)
  assert.match(shell, /maxWidth\?: string/)
  for (const [index, view] of views.entries()) {
    assert.match(view, /<AuthShell/, viewPaths[index])
    assert.match(view, /import AuthShell/, viewPaths[index])
    assert.doesNotMatch(view, /\.auth-page\s*\{\s*min-height/, viewPaths[index])
  }
})

test('administrator reset entry points reuse one temporary-password interaction', async () => {
  const [admin, passwordForm] = await Promise.all([
    readFile(new URL('../src/views/AdminUsers.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/TemporaryPasswordForm.vue', import.meta.url), 'utf8'),
  ])

  assert.equal(admin.match(/<TemporaryPasswordForm/g)?.length, 2)
  assert.match(admin, /@submit="resetPassword\(account, \$event\)"/)
  assert.match(admin, /@submit="resolveResetRequest\(request, \$event\)"/)
  assert.doesNotMatch(admin, /v-model="temporaryPassword"/)
  assert.doesNotMatch(admin, /v-model="requestTemporaryPassword"/)
  assert.doesNotMatch(admin, /临时密码至少需要 12 位/)
  assert.match(passwordForm, /minlength="12"/)
  assert.match(passwordForm, /临时密码至少需要 12 位/)
  assert.match(passwordForm, /submit: \[password: string\]/)
  assert.match(passwordForm, /cancel: \[\]/)
})

test('rule library view orchestrates reusable teaching panels instead of owning their internals', async () => {
  const [rules, analyzer, ruleCard, familyExplorer, familyExamples] = await Promise.all([
    readFile(new URL('../src/views/Rules.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/WordAnalysisPanel.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/PhonicsRuleCard.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/PhonicsFamilyExplorer.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/PhonicsFamilyExamples.vue', import.meta.url), 'utf8'),
  ])

  assert.match(rules, /<WordAnalysisPanel/)
  assert.match(rules, /<PhonicsRuleCard/)
  assert.match(rules, /<PhonicsFamilyExplorer/)
  assert.doesNotMatch(rules, /import ColorCodedWord/)
  assert.doesNotMatch(rules, /import PronunciationPractice/)
  assert.doesNotMatch(rules, /import AudioPlayer/)
  assert.doesNotMatch(rules, /import PhonemeAudio/)
  assert.doesNotMatch(rules, /class="family-card"/)
  assert.doesNotMatch(rules, /buildAnalysisWordSegments/)
  assert.match(analyzer, /import ColorCodedWord/)
  assert.match(analyzer, /buildAnalysisWordSegments/)
  assert.match(analyzer, /PronunciationPractice/)
  assert.match(ruleCard, /PhonemeAudio/)
  assert.match(ruleCard, /PronunciationPractice/)
  assert.match(ruleCard, /展开规则细节/)
  assert.match(familyExplorer, /family in spellingFamilies/)
  assert.match(familyExplorer, /family in soundFamilies/)
  assert.match(familyExplorer, /<PhonicsFamilyExamples/)
  assert.match(familyExplorer, /import PhonemeAudio/)
  assert.match(familyExamples, /example in examples/)
  assert.match(familyExamples, /import AudioPlayer/)
})

test('rule lookup commits search and analysis as one store-owned result', async () => {
  const [rules, store] = await Promise.all([
    readFile(new URL('../src/views/Rules.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/stores/learning.ts', import.meta.url), 'utf8'),
  ])

  assert.match(rules, /learningStore\.searchAndAnalyzeWord\(term\)/)
  assert.doesNotMatch(rules, /Promise\.all\(\[\s*learningStore\.searchRules/)
  assert.match(rules, /displayedTerm\.value = result\.success \? term : ''/)
  assert.match(store, /const searchAndAnalyzeWord = async/)
  assert.match(store, /Promise\.all\(\[\s*phonicsAPI\.search\(query\),\s*phonicsAPI\.analyze\(query\)/s)
  assert.match(store, /searchResults\.value = data\.rules\s*wordAnalysis\.value = data\.analysis/s)
  assert.match(store, /!result\.success[\s\S]*searchResults\.value = \[\][\s\S]*wordAnalysis\.value = null/)
})

test('study view orchestrates reusable lesson flows instead of owning their interaction state', async () => {
  const [study, store, sessionState, foundation, lesson, completion, contracts, labels] = await Promise.all([
    readFile(new URL('../src/views/Study.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/stores/learning.ts', import.meta.url), 'utf8'),
    readFile(new URL('../src/stores/studySessionState.ts', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/FoundationSoundLesson.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/StudyLessonShell.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/StudyCompletionCard.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/types/study.ts', import.meta.url), 'utf8'),
    readFile(new URL('../src/utils/studyLabels.ts', import.meta.url), 'utf8'),
  ])

  assert.match(study, /<FoundationSoundLesson/)
  assert.match(study, /<StudyLessonShell/)
  assert.match(study, /<StudyCompletionCard/)
  assert.match(store, /createStudySessionState\(\)/)
  assert.match(store, /studySession\.startSession/)
  assert.match(store, /studySession\.restoreSession/)
  assert.match(store, /studySession\.applyAnswer/)
  assert.doesNotMatch(store, /currentSession\.value = response\.data/)
  assert.match(sessionState, /session\.session_id !== sessionId/)
  assert.match(sessionState, /setSession\(session, session !== null\)/)
  assert.doesNotMatch(study, /import ColorCodedWord/)
  assert.doesNotMatch(study, /import PronunciationPractice/)
  assert.doesNotMatch(study, /import SoundBoxBuilder/)
  assert.doesNotMatch(study, /buildStudyWordSegments/)
  assert.doesNotMatch(study, /const answer = ref/)
  assert.match(foundation, /const soundHeard = ref/)
  assert.match(foundation, /const repetitions = ref/)
  assert.match(lesson, /const answer = ref/)
  assert.match(lesson, /const showHint = ref/)
  assert.match(lesson, /watch\(\(\) => props\.item, resetInteraction\)/)
  assert.match(completion, /defineProps<\{ summary: CompletionSummary \}>/)
  assert.match(contracts, /FoundationLessonCompletion/)
  assert.match(contracts, /StudyAnswerSubmission/)
  assert.match(contracts, /StudyPronunciationEvent/)
  assert.match(lesson, /import \{ lessonStageLabel, practiceKindLabel \}/)
  assert.match(labels, /Readonly<Record<string, string>>/)
})
