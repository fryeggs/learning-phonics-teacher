import assert from 'node:assert/strict'
import test from 'node:test'
import {
  captureDurationMs,
  microphoneErrorMessage,
  microphoneReadiness,
  requestMicrophone,
} from '../src/utils/microphone.mjs'
import { assessPronunciation } from '../src/utils/pronunciation.mjs'

test('microphone capture is refused honestly on an insecure page', () => {
  const result = microphoneReadiness({
    secureContext: false,
    hasMediaDevices: true,
    hasSpeechRecognition: true,
    hasMediaRecorder: true,
  })
  assert.equal(result.canCapture, false)
  assert.equal(result.reason, 'insecure-context')
})

test('recording remains available when speech recognition is unavailable', () => {
  const result = microphoneReadiness({
    secureContext: true,
    hasMediaDevices: true,
    hasSpeechRecognition: false,
    hasMediaRecorder: true,
  })
  assert.equal(result.canCapture, true)
  assert.equal(result.canAssess, false)
  assert.equal(result.canReplay, true)
  assert.equal(result.reason, 'recording-only')
})

test('short sentence shadowing accepts high ordered word coverage', () => {
  const result = assessPronunciation('The cat sat on the mat.', ['the cat sat on mat'])
  assert.equal(result.isCorrect, true)
  assert.equal(result.score, 83)
})

test('single-word recognition remains exact and phrase words stay in order', () => {
  assert.equal(assessPronunciation('cat', ['a cat']).isCorrect, false)
  assert.equal(assessPronunciation('the cat sat', ['sat the cat']).isCorrect, false)
})

test('permission errors tell the learner how to enable the microphone', () => {
  assert.match(microphoneErrorMessage('not-allowed'), /允许使用麦克风/)
  assert.match(microphoneErrorMessage('permission-timeout'), /等待麦克风权限超时/)
})

test('a child gets more recording time for a sentence than for one word', () => {
  assert.ok(captureDurationMs('The cat sat on the mat.', false) > captureDurationMs('cat', false))
  assert.ok(captureDurationMs('The cat sat on the mat.', true) > captureDurationMs('cat', true))
})

test('a pending browser permission prompt times out and late tracks are stopped', async () => {
  let resolvePermission
  let trackStopped = false
  const pendingPermission = new Promise(resolve => { resolvePermission = resolve })
  const request = requestMicrophone(() => pendingPermission, { audio: true }, 5)

  await assert.rejects(request, error => error.code === 'permission-timeout')
  resolvePermission({ getTracks: () => [{ stop: () => { trackStopped = true } }] })
  await new Promise(resolve => setTimeout(resolve, 0))

  assert.equal(trackStopped, true)
})
