export const normalizeSpeech = (value) =>
  String(value || '')
    .toLowerCase()
    .replace(/[^a-z']/g, '')

export const assessPronunciation = (target, alternatives) => {
  const normalizedTarget = normalizeSpeech(target)
  const normalizedAlternatives = alternatives.map(normalizeSpeech).filter(Boolean)
  const matchedTranscript = normalizedAlternatives.find((candidate) => candidate === normalizedTarget)
  return {
    target: normalizedTarget,
    transcript: matchedTranscript || normalizedAlternatives[0] || '',
    alternatives: normalizedAlternatives,
    isCorrect: Boolean(matchedTranscript)
  }
}
