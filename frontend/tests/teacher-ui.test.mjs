import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'
import { assessPronunciation, normalizeSpeech } from '../src/utils/pronunciation.mjs'
import { chooseTeachingVoice, loadTeachingVoice } from '../src/utils/voiceSelection.mjs'

const readView = (name) => readFile(new URL(`../src/views/${name}.vue`, import.meta.url), 'utf8')

test('encoding study hides the target spelling until feedback', async () => {
  const source = await readView('Study')
  const store = await readFile(new URL('../src/stores/learning.ts', import.meta.url), 'utf8')

  assert.match(source, /v-if="wordVisible" class="word"/)
  assert.match(source, /v-else class="word-mask"/)
  assert.doesNotMatch(source, /<span class="word">\{\{ item\.word \}\}<\/span>/)
  assert.match(source, /pendingCompletionSummary/)
  assert.match(store, /pendingCompletionSummary/)
})

test('dashboard shows daily goal and streak supervision', async () => {
  const source = await readView('Dashboard')

  assert.match(source, /completed_today/)
  assert.match(source, /daily_goal/)
  assert.match(source, /streak_days/)
  assert.match(source, /daily_plan/)
})

test('word analyzer exposes confidence and alternate sounds', async () => {
  const source = await readView('Characters')

  assert.match(source, /confidence/)
  assert.match(source, /possible_phonemes/)
  assert.match(source, /coverage_percent/)
})

test('diagnostic flow and learning path are visible', async () => {
  const diagnostic = await readView('CharacterTest')
  const study = await readView('Study')
  const progress = await readView('Progress')
  const store = await readFile(new URL('../src/stores/learning.ts', import.meta.url), 'utf8')

  assert.match(diagnostic, /startStudySession\('diagnostic'/)
  assert.match(study, /prompt_type === 'encoding'/)
  assert.match(study, /prompt_type === 'decoding'/)
  assert.match(progress, /learningPath/)
  assert.match(progress, /teacher_plan/)
  assert.match(store, /getLearningPath/)
})

test('primary learner interface is Chinese', async () => {
  const names = ['Home', 'Login', 'Register', 'Dashboard', 'Study', 'Characters', 'CharacterTest', 'Progress', 'Profile']
  const sources = await Promise.all(names.map(readView))
  const layout = await readFile(new URL('../src/components/AppLayout.vue', import.meta.url), 'utf8')
  const joined = [layout, ...sources].join('\n')

  assert.match(joined, /自然拼读英语老师/)
  assert.match(joined, /学习诊断/)
  assert.match(joined, /老师指导/)
  assert.doesNotMatch(joined, />Dashboard</)
  assert.doesNotMatch(joined, />Study</)
  assert.doesNotMatch(joined, />Progress</)
  assert.doesNotMatch(joined, />Log in</)
})

test('pronunciation matching is normalized but requires an exact word', () => {
  assert.equal(normalizeSpeech('  Cake! '), 'cake')
  assert.equal(assessPronunciation('cake', ['Cake']).isCorrect, true)
  assert.equal(assessPronunciation('cake', ['cupcake']).isCorrect, false)
  assert.equal(assessPronunciation('pat', ['pet', 'pat']).transcript, 'pat')
})

test('reference audio and read-aloud controls are visible in learning flows', async () => {
  const home = await readView('Home')
  const rules = await readView('Characters')
  const study = await readView('Study')
  const pronunciation = await readFile(new URL('../src/components/PronunciationPractice.vue', import.meta.url), 'utf8')

  assert.match(home, /AudioPlayer/)
  assert.match(rules, /AudioPlayer/)
  assert.match(study, /PronunciationPractice/)
  assert.match(pronunciation, /webkitSpeechRecognition/)
  assert.match(pronunciation, /系统识别为/)
  assert.match(pronunciation, /不能替代专业音素评分/)
})

test('a learner can listen normally, listen slowly, then repeat', async () => {
  const audio = await readFile(new URL('../src/components/AudioPlayer.vue', import.meta.url), 'utf8')
  const pronunciation = await readFile(new URL('../src/components/PronunciationPractice.vue', import.meta.url), 'utf8')

  assert.match(audio, /label\?: string/)
  assert.match(pronunciation, /1\. 正常听/)
  assert.match(pronunciation, /2\. 慢速听/)
  assert.match(pronunciation, /3\. 开始跟读/)
  assert.match(pronunciation, /:rate="0\.62"/)
})

test('teacher audio rejects effect voices and prefers a clear US voice', () => {
  const voices = [
    { name: 'Albert', lang: 'en-US', localService: true },
    { name: 'Bad News', lang: 'en-US', localService: true },
    { name: 'Daniel', lang: 'en-GB', localService: true },
    { name: 'Samantha', lang: 'en-US', localService: true },
  ]

  assert.equal(chooseTeachingVoice(voices, 'en-US')?.name, 'Samantha')
  assert.equal(chooseTeachingVoice(voices.slice(0, 2), 'en-US'), null)
})

test('teacher audio waits for browser voices to load', async () => {
  let voices = []
  let listener
  const synth = {
    getVoices: () => voices,
    addEventListener: (_event, callback) => { listener = callback },
    removeEventListener: () => {},
  }
  const pending = loadTeachingVoice(synth, 'en-US', 100)
  voices = [{ name: 'Samantha', lang: 'en-US', localService: true }]
  listener()

  assert.equal((await pending)?.name, 'Samantha')
})

test('study page renders complete sound tiles and Chinese foundations', async () => {
  const home = await readView('Home')
  const study = await readView('Study')

  assert.match(home, /5 个主要元音字母/)
  assert.match(home, /21 个辅音字母/)
  assert.match(home, /约 44 个音素/)
  assert.match(study, /item\.sound_map/)
  assert.match(study, /segment\.role_label/)
  assert.match(study, /item\.blend_text/)
  assert.match(study, /中文释义：.*item\.meaning/)
})

test('rule library teaches through six cumulative phases and truthful sound playback', async () => {
  const source = await readView('Characters')

  assert.match(source, /起步拼读/)
  assert.match(source, /短元音扩展/)
  assert.match(source, /辅音组合/)
  assert.match(source, /长元音结构/)
  assert.match(source, /复杂元音/)
  assert.match(source, /词尾与例外/)
  assert.match(source, /PhonemeAudio/)
  assert.match(source, /听这个音/)
  assert.match(source, /听组合音/)
  assert.match(source, /听代表词/)
  assert.match(source, /一句话记住/)
  assert.match(source, /代表词/)
  assert.match(source, /跟着读 3 次/)
  assert.match(source, /v-if="rule\.sound_audio_urls\.length"/)
  assert.match(source, /v-else-if="rule\.words\[0\]"/)
  assert.doesNotMatch(source, /\.wav/)
})
