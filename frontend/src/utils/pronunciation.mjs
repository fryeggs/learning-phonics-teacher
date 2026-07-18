export const normalizeSpeech = (value) =>
  String(value || '')
    .toLowerCase()
    .replace(/[^a-z']/g, '')

export const speechTokens = (value) =>
  String(value || '')
    .toLowerCase()
    .match(/[a-z']+/g) || []

const orderedMatchCount = (target, actual) => {
  const rows = Array.from({ length: target.length + 1 }, () => Array(actual.length + 1).fill(0))
  for (let i = 1; i <= target.length; i += 1) {
    for (let j = 1; j <= actual.length; j += 1) {
      rows[i][j] = target[i - 1] === actual[j - 1]
        ? rows[i - 1][j - 1] + 1
        : Math.max(rows[i - 1][j], rows[i][j - 1])
    }
  }
  return rows[target.length][actual.length]
}

export const assessPronunciation = (target, alternatives) => {
  const normalizedTarget = normalizeSpeech(target)
  const normalizedAlternatives = alternatives.map(normalizeSpeech).filter(Boolean)
  const targetTokens = speechTokens(target)
  const scored = alternatives
    .map((candidate) => ({
      raw: String(candidate || '').trim(),
      normalized: normalizeSpeech(candidate),
      tokens: speechTokens(candidate),
    }))
    .filter((candidate) => candidate.normalized)
    .map((candidate) => ({
      ...candidate,
      score: targetTokens.length <= 1
        ? Number(candidate.normalized === normalizedTarget)
        : orderedMatchCount(targetTokens, candidate.tokens) / targetTokens.length,
    }))
    .sort((left, right) => right.score - left.score)
  const best = scored[0]
  const threshold = targetTokens.length <= 1 ? 1 : 0.8
  return {
    target: normalizedTarget,
    transcript: best?.raw || '',
    alternatives: normalizedAlternatives,
    isCorrect: Boolean(best && best.score >= threshold),
    score: Math.round((best?.score || 0) * 100),
    assessmentKind: 'speech-recognition',
  }
}
