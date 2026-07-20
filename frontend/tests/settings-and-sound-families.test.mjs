import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const source = (path) => readFile(new URL(path, import.meta.url), 'utf8')

test('settings is visible and provides real account management', async () => {
  const [router, layout, settings, api, auth] = await Promise.all([
    source('../src/router/index.ts'),
    source('../src/components/AppLayout.vue'),
    source('../src/views/Settings.vue'),
    source('../src/services/api.ts'),
    source('../src/stores/auth.ts'),
  ])

  assert.match(router, /path: '\/settings'/)
  assert.match(layout, />设置</)
  assert.match(settings, /账号资料/)
  assert.match(settings, /当前密码/)
  assert.match(settings, /新密码/)
  assert.match(settings, /学习与发音/)
  assert.match(api, /changePassword/)
  assert.match(auth, /saveProfile/)
})

test('pronunciation preferences are persisted and consumed by word audio', async () => {
  const [preferences, audio] = await Promise.all([
    source('../src/stores/preferences.ts'),
    source('../src/components/AudioPlayer.vue'),
  ])

  assert.match(preferences, /phonics-teacher-preferences-v1/)
  assert.match(preferences, /speechRate/)
  assert.match(preferences, /dailyGoal/)
  assert.match(preferences, /showIpa/)
  assert.match(audio, /usePreferencesStore/)
  assert.match(audio, /preferences\.speechRate/)
})

test('sound families support both reading and spelling directions', async () => {
  const module = await import('../src/utils/soundFamilies.mjs')
  const rules = [
    { grapheme: 'a', phoneme: '/eɪ/', sound_audio_urls: ['/long-a.mp3'], sound_playback_kind: 'human-recording', words: [{ word: 'apron', meaning: '围裙' }] },
    { grapheme: 'ai', phoneme: '/eɪ/', sound_audio_urls: ['/long-a.mp3'], sound_playback_kind: 'human-recording', words: [{ word: 'rain', meaning: '雨' }] },
    { grapheme: 'ay', phoneme: '/eɪ/', sound_audio_urls: ['/long-a.mp3'], sound_playback_kind: 'human-recording', words: [{ word: 'day', meaning: '白天' }] },
    { grapheme: 'a', phoneme: '/æ/', sound_audio_urls: ['/short-a.mp3'], sound_playback_kind: 'human-recording', words: [{ word: 'cat', meaning: '猫' }] },
  ]

  const bySound = module.groupRulesBySound(rules)
  assert.deepEqual(bySound.find((family) => family.phoneme === '/eɪ/').graphemes, ['a', 'ai', 'ay'])
  assert.equal(bySound.find((family) => family.phoneme === '/eɪ/').examples[0].meaning, '围裙')
  assert.deepEqual(bySound.find((family) => family.phoneme === '/eɪ/').soundAudioUrls, ['/long-a.mp3'])

  const bySpelling = module.groupRulesBySpelling(rules)
  assert.deepEqual(bySpelling.find((family) => family.grapheme === 'a').phonemes, ['/eɪ/', '/æ/'])
  assert.deepEqual(bySpelling.find((family) => family.grapheme === 'a').sounds.map((sound) => sound.audioUrls), [
    ['/long-a.mp3'],
    ['/short-a.mp3'],
  ])
})

test('phoneme player supports ordered human recordings', async () => {
  const player = await source('../src/components/PhonemeAudio.vue')

  assert.match(player, /srcs\?: string\[\]/)
  assert.match(player, /nextAudio\.onended/)
  assert.match(player, /playNext/)
  assert.match(player, /emit\('finished'\)/)
  assert.match(player, /createGenerationGuard\(\)/)
  assert.match(player, /if \(isPlaying\.value \|\| isLoading\.value\)/)
  assert.match(player, /if \(!playbackGeneration\.isCurrent\(request\) \|\| audio !== nextAudio\) return/)
  assert.match(player, /activeAudio\.onended = null/)
})

test('rule library exposes the PDF-informed sound-family map without replacing reviewed data', async () => {
  const [rules, explorer, examples] = await Promise.all([
    source('../src/views/Rules.vue'),
    source('../src/components/PhonicsFamilyExplorer.vue'),
    source('../src/components/PhonicsFamilyExamples.vue'),
  ])
  const familyView = [rules, explorer, examples].join('\n')

  assert.match(familyView, /按字母找声音/)
  assert.match(familyView, /按声音找拼写/)
  assert.match(familyView, /soundFamilies/)
  assert.match(familyView, /meaning/)
  assert.match(familyView, /以课程中已核验的规则为准/)
  assert.match(familyView, /family\.sounds/)
  assert.match(familyView, /sound\.audioUrls/)
  assert.match(familyView, /听代表词/)
})

test('mobile navigation keeps Chinese labels on one line', async () => {
  const layout = await source('../src/components/AppLayout.vue')

  assert.match(layout, /\.nav-item\s*\{[^}]*flex:\s*0 0 auto/s)
  assert.match(layout, /\.nav-menu\s*\{[^}]*overflow-x:\s*auto/s)
  assert.match(layout, /flex:\s*0 0 100%/)
})
