const EFFECT_VOICES = new Set([
  'albert', 'bad news', 'bahh', 'bells', 'boing', 'bubbles', 'cellos', 'fred',
  'good news', 'jester', 'junior', 'organ', 'superstar', 'trinoids', 'whisper',
  'wobble', 'zarvox',
])

const normalizeLanguage = (language = '') => language.toLowerCase().replace('_', '-')

const voiceScore = (voice, requestedLanguage) => {
  const name = voice.name.toLowerCase()
  const language = normalizeLanguage(voice.lang)
  const requested = normalizeLanguage(requestedLanguage)
  if (!language.startsWith('en') || EFFECT_VOICES.has(name)) return -1

  let score = 0
  if (language === requested) score += 40
  else if (language.startsWith('en-us')) score += 35
  else score += 15
  if (/google us english/.test(name)) score += 100
  else if (/microsoft (aria|jenny|guy)/.test(name)) score += 95
  else if (/samantha/.test(name)) score += 90
  else if (/ava|allison/.test(name)) score += 80
  else if (/eddy|flo|reed|rocko|sandy|shelley/.test(name)) score += 65
  if (voice.localService) score += 5
  return score
}

export const chooseTeachingVoice = (voices, requestedLanguage = 'en-US') => {
  const ranked = voices
    .map((voice) => ({ voice, score: voiceScore(voice, requestedLanguage) }))
    .filter(({ score }) => score >= 0)
    .sort((left, right) => right.score - left.score)
  return ranked[0]?.voice ?? null
}

export const loadTeachingVoice = (speechSynthesis, requestedLanguage = 'en-US', timeoutMs = 1200) => {
  const available = chooseTeachingVoice(speechSynthesis.getVoices(), requestedLanguage)
  if (available) return Promise.resolve(available)

  return new Promise((resolve) => {
    let settled = false
    const finish = (voice) => {
      if (settled) return
      settled = true
      clearTimeout(timeout)
      speechSynthesis.removeEventListener?.('voiceschanged', onVoicesChanged)
      resolve(voice)
    }
    const onVoicesChanged = () => {
      const voice = chooseTeachingVoice(speechSynthesis.getVoices(), requestedLanguage)
      if (voice) finish(voice)
    }
    const timeout = setTimeout(() => finish(chooseTeachingVoice(speechSynthesis.getVoices(), requestedLanguage)), timeoutMs)
    speechSynthesis.addEventListener?.('voiceschanged', onVoicesChanged)
  })
}
