import assert from 'node:assert/strict'
import test from 'node:test'
import { buildAnalysisWordSegments, buildStudyWordSegments } from '../src/utils/wordSegments.mjs'

const segment = (grapheme, phoneme, role, roleLabel) => ({
  grapheme,
  phoneme,
  role,
  role_label: roleLabel,
})

test('a simple word separates consonants and its vowel by sound role', () => {
  const result = buildStudyWordSegments('pat', [
    segment('p', '/p/', 'consonant', '辅音'),
    segment('a', '/æ/', 'vowel', '元音'),
    segment('t', '/t/', 'consonant', '辅音'),
  ])

  assert.deepEqual(result.map(({ text, role }) => ({ text, role })), [
    { text: 'p', role: 'consonant' },
    { text: 'a', role: 'vowel' },
    { text: 't', role: 'consonant' },
  ])
})

test('a consonant team remains one visual and sound unit', () => {
  const result = buildStudyWordSegments('ship', [
    segment('sh', '/ʃ/', 'consonant-team', '辅音组合'),
    segment('i', '/ɪ/', 'vowel', '元音'),
    segment('p', '/p/', 'consonant', '辅音'),
  ])

  assert.equal(result[0].text, 'sh')
  assert.equal(result[0].role, 'consonant-team')
})

test('split digraph endpoints share one numbered visual group', () => {
  const result = buildStudyWordSegments('cake', [
    segment('c', '/k/', 'consonant', '辅音'),
    segment('a_e', '/eɪ/', 'vowel-team', '分离元音组合'),
    segment('k', '/k/', 'consonant', '辅音'),
  ])

  assert.deepEqual(result.map(({ text, role }) => ({ text, role })), [
    { text: 'c', role: 'consonant' },
    { text: 'a', role: 'vowel-team' },
    { text: 'k', role: 'consonant' },
    { text: 'e', role: 'vowel-team' },
  ])
  assert.equal(result[1].groupLabel, '1')
  assert.equal(result[3].groupLabel, '1')
})

test('analyzer positions reproduce the curated split-digraph display', () => {
  const result = buildAnalysisWordSegments('cake', [
    { ...segment('c', '/k/', 'consonant', '辅音'), start: 0, end: 1, positions: [0] },
    { ...segment('a_e', '/eɪ/', 'vowel-team', '分离元音组合'), start: 1, end: 4, positions: [1, 3] },
    { ...segment('k', '/k/', 'consonant', '辅音'), start: 2, end: 3, positions: [2] },
  ])

  assert.deepEqual(result.map(({ text, role }) => ({ text, role })), [
    { text: 'c', role: 'consonant' },
    { text: 'a', role: 'vowel-team' },
    { text: 'k', role: 'consonant' },
    { text: 'e', role: 'vowel-team' },
  ])
  assert.equal(result[1].groupLabel, result[3].groupLabel)
})

test('whole-word irregularity takes priority over overlapping rules', () => {
  const result = buildAnalysisWordSegments('people', [
    { ...segment('people', '/ˈpiːpəl/', 'irregular', '不规则整词'), start: 0, end: 6 },
    { ...segment('e_e', '/iː/', 'vowel-team', '分离元音组合'), start: 1, end: 6 },
  ])

  assert.equal(result.length, 1)
  assert.equal(result[0].text, 'people')
  assert.equal(result[0].role, 'irregular')
})

test('unmatched letters remain visible as explicitly unknown', () => {
  const result = buildAnalysisWordSegments('zax', [], [{ text: 'zax', start: 0, end: 3 }])

  assert.equal(result.map(part => part.text).join(''), 'zax')
  assert.ok(result.every(part => part.role === 'unknown'))
})
