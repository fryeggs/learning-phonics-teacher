import assert from 'node:assert/strict'
import test from 'node:test'
import { scrambleTileIds, spellingAnswerFromSegments } from '../src/utils/soundTiles.mjs'

test('sound tiles are deterministic but are not presented in answer order', () => {
  const ids = ['0-s', '1-a', '2-t']
  const first = scrambleTileIds(ids, 'sat')
  const second = scrambleTileIds(ids, 'sat')

  assert.deepEqual(first, second)
  assert.deepEqual([...first].sort(), [...ids].sort())
  assert.notDeepEqual(first, ids)
})

test('completed encoding boxes produce the word only in the expected sound order', () => {
  const correct = [
    { grapheme: 'c', expectedIndex: 0 },
    { grapheme: 'a_e', expectedIndex: 1 },
    { grapheme: 'k', expectedIndex: 2 },
  ]
  const wrong = [correct[1], correct[0], correct[2]]

  assert.equal(spellingAnswerFromSegments(correct, 'cake'), 'cake')
  assert.equal(spellingAnswerFromSegments(wrong, 'cake'), 'aeck')
  assert.equal(spellingAnswerFromSegments([correct[0], null, correct[2]], 'cake'), '')
})
