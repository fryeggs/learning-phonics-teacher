const hashSeed = (value) => Array.from(String(value || '')).reduce(
  (hash, character) => ((hash * 31) + character.charCodeAt(0)) >>> 0,
  2166136261,
)

export const scrambleTileIds = (ids, seed = '') => {
  const original = [...ids]
  const result = [...ids]
  let state = hashSeed(seed)
  for (let index = result.length - 1; index > 0; index -= 1) {
    state = ((state * 1664525) + 1013904223) >>> 0
    const swapIndex = state % (index + 1)
    ;[result[index], result[swapIndex]] = [result[swapIndex], result[index]]
  }
  if (result.length > 1 && result.every((id, index) => id === original[index])) {
    result.push(result.shift())
  }
  return result
}

export const spellingAnswerFromSegments = (segments, expectedWord) => {
  if (!segments.length || segments.some(segment => !segment)) return ''
  const inExpectedOrder = segments.every((segment, index) => segment.expectedIndex === index)
  if (inExpectedOrder) return String(expectedWord || '').toLowerCase()
  return segments.map(segment => segment.grapheme.replace('_', '')).join('').toLowerCase()
}
