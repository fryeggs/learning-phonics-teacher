import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'
import { assessPronunciation, normalizeSpeech } from '../src/utils/pronunciation.mjs'
import { chooseTeachingVoice, loadTeachingVoice } from '../src/utils/voiceSelection.mjs'

const readView = (name) => readFile(new URL(`../src/views/${name}.vue`, import.meta.url), 'utf8')
const readComponent = (name) => readFile(new URL(`../src/components/${name}.vue`, import.meta.url), 'utf8')

test('encoding study hides the target spelling until feedback', async () => {
  const source = await readComponent('StudyLessonShell')
  const study = await readView('Study')
  const store = await readFile(new URL('../src/stores/learning.ts', import.meta.url), 'utf8')

  assert.match(source, /<ColorCodedWord/)
  assert.match(source, /v-if="wordVisible"/)
  assert.match(source, /buildStudyWordSegments/)
  assert.match(source, /v-else class="word-mask"/)
  assert.doesNotMatch(source, /<span class="word">\{\{ item\.word \}\}<\/span>/)
  assert.match(study, /pendingCompletionSummary/)
  assert.match(store, /pendingCompletionSummary/)
})

test('guided correction is separated from a different-word independent exit check', async () => {
  const [lesson, completion, labels] = await Promise.all([
    readComponent('StudyLessonShell'),
    readComponent('StudyCompletionCard'),
    readFile(new URL('../src/utils/studyLabels.ts', import.meta.url), 'utf8'),
  ])
  const source = [lesson, completion, labels].join('\n')
  const types = await readFile(new URL('../src/types/phonics.ts', import.meta.url), 'utf8')

  assert.match(source, /回教：只修一个音块/)
  assert.match(source, /回访：撤提示换词独立做/)
  assert.match(source, /本课出口复测/)
  assert.match(source, /独立作答正确率/)
  assert.match(source, /同词引导重做只算练习，不会冒充独立掌握/)
  assert.match(source, /unresolved_errors/)
  assert.match(types, /independent_accuracy_rate/)
  assert.match(types, /repair_phase\?: 'guided' \| 'independent_check'/)
})

test('dashboard shows daily goal and streak supervision', async () => {
  const source = await readView('Dashboard')

  assert.match(source, /completed_today/)
  assert.match(source, /daily_goal/)
  assert.match(source, /streak_days/)
  assert.match(source, /daily_plan/)
})

test('word analyzer shows one current sound with beginner Chinese cues', async () => {
  const [rules, analyzer] = await Promise.all([
    readView('Rules'),
    readComponent('WordAnalysisPanel'),
  ])

  assert.match(rules, /WordAnalysisPanel/)
  assert.match(analyzer, /confidence/)
  assert.match(analyzer, /match\.sound_hint/)
  assert.match(analyzer, /pronunciation_hint/)
  assert.match(analyzer, /整词中文近似/)
  assert.match(analyzer, /整词国际音标/)
  assert.match(analyzer, /看块 → 说音 → 连读/)
  assert.doesNotMatch(analyzer, /possible_phonemes\.join/)
  assert.match(analyzer, /coverage_percent/)
  assert.match(analyzer, /课程校订切分/)
  assert.match(analyzer, /规则推测，需核对词典/)
})

test('diagnostic flow and learning path are visible', async () => {
  const diagnostic = await readView('Diagnostic')
  const study = await readComponent('StudyLessonShell')
  const progress = await readView('Progress')
  const store = await readFile(new URL('../src/stores/learning.ts', import.meta.url), 'utf8')

  assert.match(diagnostic, /startStudySession\('diagnostic'/)
  assert.match(study, /prompt_type === 'encoding'/)
  assert.match(study, /prompt_type === 'decoding'/)
  assert.match(progress, /learningPath/)
  assert.match(progress, /teacher_plan/)
  assert.match(progress, /loadLearningPath\(\)/)
  assert.doesNotMatch(progress, /loadProgress\(\)/)
  assert.match(store, /getLearningPath/)
})

test('primary learner interface is Chinese', async () => {
  const names = ['Home', 'Login', 'Register', 'Dashboard', 'Study', 'Rules', 'Diagnostic', 'Progress', 'Profile']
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
  const rules = await readView('Rules')
  const [lesson, foundation, familyExplorer, familyExamples] = await Promise.all([
    readComponent('StudyLessonShell'),
    readComponent('FoundationSoundLesson'),
    readComponent('PhonicsFamilyExplorer'),
    readComponent('PhonicsFamilyExamples'),
  ])
  const study = [lesson, foundation].join('\n')
  const ruleLibrary = [rules, familyExplorer, familyExamples].join('\n')
  const pronunciation = await readFile(new URL('../src/components/PronunciationPractice.vue', import.meta.url), 'utf8')

  assert.match(home, /AudioPlayer/)
  assert.match(ruleLibrary, /AudioPlayer/)
  assert.match(study, /PronunciationPractice/)
  assert.match(pronunciation, /webkitSpeechRecognition/)
  assert.match(pronunciation, /navigator\.mediaDevices\.getUserMedia/)
  assert.match(pronunciation, /new MediaRecorder/)
  assert.match(pronunciation, /window\.isSecureContext/)
  assert.match(pronunciation, /VITE_SECURE_APP_URL/)
  assert.match(pronunciation, /系统识别为/)
  assert.match(pronunciation, /不是专业音素评分/)
  assert.match(pronunciation, /不上传服务器/)
  assert.match(pronunciation, /const releaseRecordedAudio/)
  assert.match(pronunciation, /if \(!disposed && recordedChunks\.length\)/)
  assert.match(pronunciation, /recordedChunks = \[\]/)
  assert.match(pronunciation, /onUnmounted\([\s\S]*releaseRecordedAudio\(\)/)
})

test('a learner can listen normally, listen slowly, then repeat', async () => {
  const audio = await readFile(new URL('../src/components/AudioPlayer.vue', import.meta.url), 'utf8')
  const pronunciation = await readFile(new URL('../src/components/PronunciationPractice.vue', import.meta.url), 'utf8')

  assert.match(audio, /label\?: string/)
  assert.match(pronunciation, /1\. 正常听/)
  assert.match(pronunciation, /2\. 慢速听/)
  assert.match(pronunciation, /3\. 开麦跟读/)
  assert.match(pronunciation, /:rate="0\.62"/)
  assert.match(pronunciation, /@finished="markReferenceHeard"/)
  assert.match(pronunciation, /!referenceHeard/)
  assert.match(audio, /if \(isPlaying\.value \|\| isLoading\.value\)/)
  assert.match(audio, /canceled.*interrupted/)
})

test('read-aloud cancels pending voice selection before playback or teardown', async () => {
  const audio = await readComponent('AudioPlayer')

  assert.match(audio, /createGenerationGuard\(\)/)
  assert.match(audio, /if \(isPlaying\.value \|\| isLoading\.value\)/)
  assert.match(audio, /const request = playbackGeneration\.capture\(\)/)
  assert.match(audio, /if \(disposed \|\| !playbackGeneration\.isCurrent\(request\)\) return/)
  assert.match(audio, /onUnmounted\(\(\) => \{[\s\S]*disposed = true[\s\S]*stop\(\)/)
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
  const study = await readComponent('StudyLessonShell')

  assert.match(home, /5 个主要元音字母/)
  assert.match(home, /21 个辅音字母/)
  assert.match(home, /约 44 个音素/)
  assert.match(study, /item\.sound_map/)
  assert.match(study, /segment\.role_label/)
  assert.match(study, /item\.blend_text/)
  assert.match(study, /国际音标/)
  assert.doesNotMatch(study, /v-if="preferences\.showIpa"/)
  assert.doesNotMatch(study, /preferences\.showIpa \? item\.blend_text : item\.word/)
  assert.match(study, /中文释义：.*item\.meaning/)
})

test('child lesson uses sound boxes, short stages, and a decodable story', async () => {
  const study = await readView('Study')
  const [lesson, soundBoxes, storyReader] = await Promise.all([
    readComponent('StudyLessonShell'),
    readFile(new URL('../src/components/SoundBoxBuilder.vue', import.meta.url), 'utf8'),
    readFile(new URL('../src/components/StoryReader.vue', import.meta.url), 'utf8'),
  ])

  assert.match(lesson, /SoundBoxBuilder/)
  assert.match(lesson, /StoryReader/)
  assert.match(study, /今天的 8 分钟任务/)
  assert.match(soundBoxes, /draggable="true"/)
  assert.match(soundBoxes, /点一下也能放进音素格/)
  assert.match(soundBoxes, /scrambleTileIds/)
  assert.match(soundBoxes, /mode === 'encoding'/)
  assert.match(storyReader, /逐词听读/)
  assert.match(storyReader, /heart_words/)
  assert.match(storyReader, /跟读这句/)
  assert.match(storyReader, /PronunciationPractice/)
})

test('dashboard leads with a child mission and keeps an actionable parent report', async () => {
  const source = await readView('Dashboard')

  assert.match(source, /today_mission/)
  assert.match(source, /本周学习天数/)
  assert.match(source, /家长周报/)
  assert.match(source, /home_activity/)
  assert.match(source, /起步音进度/)
  assert.match(source, /daily_plan\.summary/)
  assert.doesNotMatch(source, />连续学习</)
})

test('rule library teaches through six cumulative phases and truthful sound playback', async () => {
  const [rules, analyzer, ruleCard, familyExplorer, familyExamples] = await Promise.all([
    readView('Rules'),
    readComponent('WordAnalysisPanel'),
    readComponent('PhonicsRuleCard'),
    readComponent('PhonicsFamilyExplorer'),
    readComponent('PhonicsFamilyExamples'),
  ])
  const source = [rules, analyzer, ruleCard, familyExplorer, familyExamples].join('\n')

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
  assert.match(source, /整词国际音标/)
  assert.match(source, /analysis\.word_ipa/)
  assert.match(source, /isWholeWordQuery/)
  assert.match(source, /setTimeout[\s\S]*300/)
  assert.match(source, /:mode="familyBrowseMode"/)
  assert.match(source, /v-if="mode === 'spelling'" class="family-grid"/)
  assert.match(source, /v-else class="family-grid"/)
  assert.doesNotMatch(source, /v-if="preferences\.showIpa"/)
  assert.match(source, /代表词/)
  assert.match(source, /开麦跟读代表词/)
  assert.match(source, /PronunciationPractice/)
  assert.match(source, /rule\.words\[0\]\.word_ipa/)
  assert.match(source, /v-if="props\.rule\.sound_audio_urls\.length"/)
  assert.match(source, /v-else-if="props\.rule\.words\[0\]"/)
  assert.doesNotMatch(source, /\.wav/)
})

test('study and rule lookup share an accessible semantic word color system', async () => {
  const [study, rules, analyzer, component] = await Promise.all([
    readComponent('StudyLessonShell'),
    readView('Rules'),
    readComponent('WordAnalysisPanel'),
    readFile(new URL('../src/components/ColorCodedWord.vue', import.meta.url), 'utf8'),
  ])

  assert.match(study, /ColorCodedWord/)
  assert.match(study, /show-legend="teachingRevealed"/)
  assert.match(rules, /WordAnalysisPanel/)
  assert.match(analyzer, /buildAnalysisWordSegments/)
  assert.match(analyzer, /match\.role_label/)
  assert.match(component, /aria-label="description"/)
  assert.match(component, /相同数字表示同一个分离元音组合/)
  assert.match(component, /border-bottom-style: double/)
  assert.match(component, /text-decoration-style: wavy/)
})
