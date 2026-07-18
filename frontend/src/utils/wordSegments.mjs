const UNKNOWN_ROLE = { role: 'unknown', role_label: '待确认' }

const range = (start, end) => Array.from({ length: Math.max(0, end - start) }, (_, index) => start + index)

const availableAt = (word, token, start, assignments) => (
  word.slice(start, start + token.length).toLowerCase() === token.toLowerCase()
  && range(start, start + token.length).every((position) => !assignments[position])
)

const findAvailable = (word, token, assignments, reverse = false) => {
  const starts = range(0, word.length - token.length + 1)
  if (reverse) starts.reverse()
  return starts.find((start) => availableAt(word, token, start, assignments))
}

const assign = (assignments, positions, source) => {
  for (const position of positions) {
    if (position >= 0 && position < assignments.length && !assignments[position]) {
      assignments[position] = source
    }
  }
}

const collapseAssignments = (word, assignments) => {
  const segments = []
  let start = 0
  while (start < word.length) {
    const source = assignments[start] || { id: `unknown-${start}`, ...UNKNOWN_ROLE }
    let end = start + 1
    while (end < word.length && assignments[end]?.id === source.id) end += 1
    segments.push({
      text: word.slice(start, end),
      role: source.role || UNKNOWN_ROLE.role,
      roleLabel: source.role_label || UNKNOWN_ROLE.role_label,
      phoneme: source.phoneme || '',
      groupLabel: source.groupLabel || '',
      start,
      end,
    })
    start = end
  }
  return segments
}

export const buildStudyWordSegments = (word, soundMap = []) => {
  if (!word) return []
  const irregular = soundMap.find((segment) => segment.role === 'irregular')
  if (irregular) {
    return [{
      text: word,
      role: irregular.role,
      roleLabel: irregular.role_label,
      phoneme: irregular.phoneme || '',
      groupLabel: '',
      start: 0,
      end: word.length,
    }]
  }

  const assignments = Array(word.length).fill(null)
  let splitGroup = 0

  soundMap.forEach((segment, index) => {
    if (!segment.grapheme?.includes('_')) return
    const [first, last] = segment.grapheme.split('_', 2)
    const firstStart = findAvailable(word, first, assignments)
    const lastStart = findAvailable(word, last, assignments, true)
    if (firstStart === undefined || lastStart === undefined || lastStart <= firstStart) return
    splitGroup += 1
    const source = { ...segment, id: `study-${index}`, groupLabel: String(splitGroup) }
    assign(assignments, range(firstStart, firstStart + first.length), source)
    assign(assignments, range(lastStart, lastStart + last.length), source)
  })

  soundMap.forEach((segment, index) => {
    if (!segment.grapheme || segment.grapheme.includes('_')) return
    const start = findAvailable(word, segment.grapheme, assignments)
    if (start === undefined) return
    assign(assignments, range(start, start + segment.grapheme.length), { ...segment, id: `study-${index}` })
  })

  return collapseAssignments(word, assignments)
}

const positionsForMatch = (match) => {
  if (Array.isArray(match.positions) && match.positions.length) return match.positions
  if (match.grapheme?.includes('_')) return [match.start, match.end - 1]
  return range(match.start, match.end)
}

export const buildAnalysisWordSegments = (word, matches = [], unknownParts = []) => {
  if (!word) return []
  const irregular = matches.find((match) => match.role === 'irregular' && match.start === 0 && match.end === word.length)
  if (irregular) {
    return [{
      text: word,
      role: irregular.role,
      roleLabel: irregular.role_label,
      phoneme: irregular.phoneme || '',
      groupLabel: '',
      start: 0,
      end: word.length,
    }]
  }

  const assignments = Array(word.length).fill(null)
  let splitGroup = 0
  const ordered = [...matches].sort((left, right) => {
    const leftSplit = left.grapheme?.includes('_') ? 1 : 0
    const rightSplit = right.grapheme?.includes('_') ? 1 : 0
    return rightSplit - leftSplit || positionsForMatch(right).length - positionsForMatch(left).length || left.start - right.start
  })

  ordered.forEach((match, index) => {
    const isSplit = match.grapheme?.includes('_')
    if (isSplit) splitGroup += 1
    const source = {
      ...UNKNOWN_ROLE,
      ...match,
      id: `analysis-${index}`,
      groupLabel: isSplit ? String(splitGroup) : '',
    }
    assign(assignments, positionsForMatch(match), source)
  })

  unknownParts.forEach((part, index) => {
    assign(assignments, range(part.start, part.end), { id: `unknown-${index}`, ...UNKNOWN_ROLE })
  })
  return collapseAssignments(word, assignments)
}
