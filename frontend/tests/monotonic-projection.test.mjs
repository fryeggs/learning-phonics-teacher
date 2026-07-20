import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

import { mergeMonotonicProjection } from '../src/utils/monotonicProjection.ts'

const versionOf = (value) => value.count

test('a lower-version delayed projection cannot roll state back', () => {
  const current = { count: 2, label: 'second' }
  const delayed = { count: 1, label: 'first' }

  assert.equal(mergeMonotonicProjection(current, delayed, versionOf), current)
})

test('equal or greater versions accept the newest complete projection', () => {
  const first = { count: 1, label: 'first' }
  const refreshed = { count: 1, label: 'refreshed' }
  const second = { count: 2, label: 'second' }

  assert.equal(mergeMonotonicProjection(null, first, versionOf), first)
  assert.equal(mergeMonotonicProjection(first, refreshed, versionOf), refreshed)
  assert.equal(mergeMonotonicProjection(first, second, versionOf), second)
})

test('pronunciation and foundation projections share one monotonic policy', async () => {
  const store = await readFile(new URL('../src/stores/learning.ts', import.meta.url), 'utf8')

  assert.equal(store.match(/mergeMonotonicProjection\(/g)?.length, 4)
  assert.match(store, /const pronunciationVersion = .*total_attempts/)
  assert.match(store, /const foundationVersion = .*completed_count/)
  assert.doesNotMatch(store, /pronunciationSummary\.value = response\.data(?:\.pronunciation)?\s*$/m)
  assert.doesNotMatch(store, /foundationStatus\.value = response\.data\s*$/m)
})
