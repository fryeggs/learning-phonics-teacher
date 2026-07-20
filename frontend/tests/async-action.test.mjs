import assert from 'node:assert/strict'
import test from 'node:test'

import { createAsyncActionRunner } from '../src/utils/asyncAction.ts'

const deferred = () => {
  let resolve
  let reject
  const promise = new Promise((resolvePromise, rejectPromise) => {
    resolve = resolvePromise
    reject = rejectPromise
  })
  return { promise, resolve, reject }
}

test('shared async runner keeps loading until every tracked action settles', async () => {
  const loading = { value: false }
  const error = { value: null }
  const run = createAsyncActionRunner(loading, error)
  const first = deferred()
  const second = deferred()

  const firstResult = run(() => first.promise, '第一个请求失败')
  const secondResult = run(() => second.promise, '第二个请求失败')
  assert.equal(loading.value, true)

  second.resolve('newer')
  assert.deepEqual(await secondResult, { success: true, data: 'newer' })
  assert.equal(loading.value, true)

  first.resolve('older')
  assert.deepEqual(await firstResult, { success: true, data: 'older' })
  assert.equal(loading.value, false)
})

test('an older failure cannot overwrite the latest request state or its own result', async () => {
  const loading = { value: false }
  const error = { value: null }
  const run = createAsyncActionRunner(loading, error)
  const older = deferred()
  const newer = deferred()

  const olderResult = run(() => older.promise, '较早请求失败')
  const newerResult = run(() => newer.promise, '较新请求失败')
  newer.resolve(undefined)
  assert.deepEqual(await newerResult, { success: true })
  assert.equal(error.value, null)

  older.reject(new Error('private diagnostic'))
  assert.deepEqual(await olderResult, { success: false, error: '较早请求失败' })
  assert.equal(error.value, null)
  assert.equal(loading.value, false)
})

test('untracked actions share error ordering without changing visible loading', async () => {
  const loading = { value: false }
  const error = { value: null }
  const run = createAsyncActionRunner(loading, error)
  const request = deferred()

  const result = run(() => request.promise, '静默请求失败', { trackLoading: false })
  assert.equal(loading.value, false)
  request.reject({ response: { data: { detail: '登录状态失效' } } })

  assert.deepEqual(await result, { success: false, error: '登录状态失效' })
  assert.equal(error.value, '登录状态失效')
  assert.equal(loading.value, false)
})
