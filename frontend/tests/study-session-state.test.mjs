import assert from 'node:assert/strict'
import test from 'node:test'

import { createStudySessionState } from '../src/stores/studySessionState.ts'

const item = (word) => ({ word, expected_answer: word })
const session = (id, word = 'cat') => ({
  session_id: id,
  current_item: item(word),
  progress: { current: 1, total: 2, correct: 0, percentage: 0 },
})
const feedback = { category: 'correct', teacher_explanation: '很好' }
const summary = { total_items: 1, correct_answers: 1, recommendations: [] }

test('one session state machine owns start, feedback, and next-item transitions', () => {
  const state = createStudySessionState()
  state.startSession(session('first'))

  assert.equal(state.hasActiveSession.value, true)
  assert.equal(state.currentItem.value.word, 'cat')
  assert.equal(state.applyAnswer('first', {
    session_completed: false,
    feedback,
    next_item: item('ship'),
    progress: { current: 2, total: 2, correct: 1, percentage: 50 },
  }), true)
  assert.equal(state.currentItem.value.word, 'cat')
  assert.equal(state.pendingNextItem.value.word, 'ship')
  assert.deepEqual(state.lastFeedback.value, feedback)

  state.continueSession()
  assert.equal(state.currentItem.value.word, 'ship')
  assert.equal(state.pendingNextItem.value, null)
  assert.equal(state.lastFeedback.value, null)
  assert.equal(state.sessionProgress.value.current, 2)
})

test('a late answer from an older session cannot mutate the current session', () => {
  const state = createStudySessionState()
  state.startSession(session('new-session', 'rain'))

  assert.equal(state.applyAnswer('old-session', {
    session_completed: true,
    feedback,
    summary,
  }), false)
  assert.equal(state.currentSession.value.session_id, 'new-session')
  assert.equal(state.currentItem.value.word, 'rain')
  assert.equal(state.lastFeedback.value, null)
  assert.equal(state.pendingCompletionSummary.value, null)
})

test('a late restore cannot replace a newer session start', () => {
  const state = createStudySessionState()
  const restoreRequest = state.beginReplacement()
  const startRequest = state.beginReplacement()

  assert.equal(state.startSession(session('new-session', 'rain'), startRequest), true)
  assert.equal(state.restoreSession(session('old-session', 'cat'), restoreRequest), false)
  assert.equal(state.currentSession.value.session_id, 'new-session')
  assert.equal(state.currentItem.value.word, 'rain')
})

test('ending a session invalidates an outstanding replacement', () => {
  const state = createStudySessionState()
  const request = state.beginReplacement()

  state.endSession()

  assert.equal(state.startSession(session('late-session'), request), false)
  assert.equal(state.currentSession.value, null)
})

test('completion is shown after continue and survives a null restore response', () => {
  const state = createStudySessionState()
  state.startSession(session('complete-me'))
  state.applyAnswer('complete-me', {
    session_completed: true,
    feedback,
    summary,
  })

  state.continueSession()
  assert.equal(state.currentSession.value, null)
  assert.equal(state.currentItem.value, null)
  assert.deepEqual(state.completionSummary.value, summary)

  state.restoreSession(null)
  assert.deepEqual(state.completionSummary.value, summary)
  assert.equal(state.hasActiveSession.value, false)
})

test('a null restore response clears stale active and pending work', () => {
  const state = createStudySessionState()
  state.startSession(session('stale'))
  state.applyAnswer('stale', {
    session_completed: false,
    feedback,
    next_item: item('next'),
    progress: { current: 2, total: 2, correct: 1, percentage: 50 },
  })

  state.restoreSession(null)
  assert.equal(state.currentSession.value, null)
  assert.equal(state.currentItem.value, null)
  assert.equal(state.pendingNextItem.value, null)
  assert.equal(state.lastFeedback.value, null)
})
