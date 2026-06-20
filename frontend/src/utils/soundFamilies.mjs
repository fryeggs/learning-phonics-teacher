const unique = (values) => [...new Set(values.filter(Boolean))]

const examplesFrom = (rules) => {
  const seen = new Set()
  const examples = []
  for (const rule of rules) {
    for (const word of rule.words || []) {
      const key = word.word.toLowerCase()
      if (seen.has(key)) continue
      seen.add(key)
      examples.push({ word: word.word, meaning: word.meaning })
      if (examples.length === 6) return examples
    }
  }
  return examples
}

const soundFrom = (rule) => ({
  phoneme: rule.phoneme,
  audioUrls: rule.sound_audio_urls?.length
    ? rule.sound_audio_urls
    : rule.sound_audio_url ? [rule.sound_audio_url] : [],
  playbackKind: rule.sound_playback_kind || (rule.sound_audio_url ? 'human-recording' : 'anchor-word'),
  anchorWord: rule.words?.[0]?.word || '',
})

export const groupRulesBySound = (rules) => {
  const grouped = new Map()
  for (const rule of rules) {
    if (!rule.phoneme || !rule.grapheme || rule.rule_type === 'tricky-word') continue
    if (!grouped.has(rule.phoneme)) grouped.set(rule.phoneme, [])
    grouped.get(rule.phoneme).push(rule)
  }
  return [...grouped.entries()].map(([phoneme, familyRules]) => ({
    phoneme,
    graphemes: unique(familyRules.map((rule) => rule.grapheme)),
    examples: examplesFrom(familyRules),
    soundAudioUrls: soundFrom(familyRules.find((rule) => rule.sound_audio_urls?.length || rule.sound_audio_url) || familyRules[0]).audioUrls,
    playbackKind: soundFrom(familyRules.find((rule) => rule.sound_audio_urls?.length || rule.sound_audio_url) || familyRules[0]).playbackKind,
    anchorWord: familyRules[0]?.words?.[0]?.word || '',
  })).sort((a, b) => a.phoneme.localeCompare(b.phoneme))
}

export const groupRulesBySpelling = (rules) => {
  const grouped = new Map()
  for (const rule of rules) {
    if (!rule.grapheme || !rule.phoneme || rule.rule_type === 'tricky-word') continue
    if (!grouped.has(rule.grapheme)) grouped.set(rule.grapheme, [])
    grouped.get(rule.grapheme).push(rule)
  }
  return [...grouped.entries()].map(([grapheme, familyRules]) => {
    const sounds = []
    const seen = new Set()
    for (const rule of familyRules) {
      if (seen.has(rule.phoneme)) continue
      seen.add(rule.phoneme)
      sounds.push(soundFrom(rule))
    }
    return {
      grapheme,
      phonemes: sounds.map((sound) => sound.phoneme),
      sounds,
      examples: examplesFrom(familyRules),
    }
  }).sort((a, b) => a.grapheme.localeCompare(b.grapheme))
}
