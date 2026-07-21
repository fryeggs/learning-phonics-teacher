import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

import { createAuthIdentityState } from '../src/stores/authIdentityState.ts'
import { createGenerationGuard } from '../src/utils/generationGuard.ts'

test('generation guard invalidates captured asynchronous work', () => {
  const generation = createGenerationGuard()
  const request = generation.capture()

  generation.advance()

  assert.equal(generation.isCurrent(request), false)
  assert.equal(generation.isCurrent(generation.capture()), true)
})

test('clearing identity rejects a response captured before logout', () => {
  const user = { value: { id: 1 } }
  const identity = createAuthIdentityState(user)
  const request = identity.capture()

  identity.clear()

  assert.equal(identity.replace(request, { id: 1 }), false)
  assert.equal(user.value, null)
})

test('only the latest authentication replacement may establish identity', () => {
  const user = { value: null }
  const identity = createAuthIdentityState(user)
  const first = identity.beginReplacement()
  const second = identity.beginReplacement()

  assert.equal(identity.replace(first, { id: 1 }), false)
  assert.equal(identity.replace(second, { id: 2 }), true)
  assert.deepEqual(user.value, { id: 2 })
})

test('auth store reuses the identity boundary for asynchronous writes', async () => {
  const auth = await readFile(new URL('../src/stores/auth.ts', import.meta.url), 'utf8')

  assert.match(auth, /createAuthIdentityState\(user\)/)
  assert.match(auth, /const request = identity\.capture\(\)/)
  assert.match(auth, /identity\.replace\(request, response\.data\)/)
  assert.match(auth, /const request = identity\.beginReplacement\(\)/)
  assert.match(auth, /identity\.clear\(\)/)
  assert.match(auth, /finally \{\s*window\.location\.href = '\/login'/s)
})

test('API credential refresh reuses generations and rejects superseded results', async () => {
  const api = await readFile(new URL('../src/services/api.ts', import.meta.url), 'utf8')

  assert.match(api, /createGenerationGuard\(\)/)
  assert.match(api, /const clearLocalCredentials/)
  assert.doesNotMatch(api, /if \(!accessToken\) return \{ status: 'superseded' \}/)
  assert.match(api, /if \(!credentialGeneration\.isCurrent\(generation\)\) return \{ status: 'superseded' \}/)
  assert.match(api, /establishLocalCredentials\(access_token, user\)/)
  assert.match(api, /refresh\.status === 'superseded'/)
  assert.match(api, /credentialGeneration\.isCurrent\(refresh\.generation\)/)
  assert.match(api, /logout: async \(\) => \{\s*clearLocalCredentials\(\)/s)
})
