import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

import {
  readStorageJson,
  removeStorageItem,
  writeStorageJson,
} from '../src/utils/browserStorage.ts'

const memoryStorage = () => {
  const values = new Map()
  return {
    getItem: (key) => values.get(key) ?? null,
    setItem: (key, value) => values.set(key, value),
    removeItem: (key) => values.delete(key),
  }
}

test('browser storage adapter preserves normal JSON values', () => {
  const storage = memoryStorage()

  assert.equal(writeStorageJson(storage, 'preferences', { dailyGoal: 8 }), true)
  assert.deepEqual(readStorageJson(storage, 'preferences'), { dailyGoal: 8 })
  assert.equal(removeStorageItem(storage, 'preferences'), true)
  assert.equal(readStorageJson(storage, 'preferences'), null)
})

test('invalid or unavailable storage never interrupts the caller', () => {
  const corrupt = memoryStorage()
  corrupt.setItem('user', '{broken')
  assert.equal(readStorageJson(corrupt, 'user'), null)
  assert.equal(corrupt.getItem('user'), null)

  const unavailable = {
    getItem: () => { throw new Error('blocked') },
    setItem: () => { throw new Error('blocked') },
    removeItem: () => { throw new Error('blocked') },
  }
  assert.equal(readStorageJson(unavailable, 'user'), null)
  assert.equal(writeStorageJson(unavailable, 'user', {}), false)
  assert.equal(removeStorageItem(unavailable, 'user'), false)
})

test('authentication and preferences reuse the safe storage boundary', async () => {
  const [api, preferences] = await Promise.all([
    readFile(new URL('../src/services/api.ts', import.meta.url), 'utf8'),
    readFile(new URL('../src/stores/preferences.ts', import.meta.url), 'utf8'),
  ])

  assert.match(api, /writeStorageJson\(localStorage, 'user_info'/)
  assert.match(api, /readStorageJson\(localStorage, 'user_info'\)/)
  assert.match(api, /removeStorageItem\(localStorage, 'user_info'\)/)
  assert.match(preferences, /readStorageJson<SavedPreferences>/)
  assert.match(preferences, /writeStorageJson\(window\.localStorage, STORAGE_KEY/)
  assert.doesNotMatch(`${api}\n${preferences}`, /localStorage\.(?:getItem|setItem|removeItem)/)
})
