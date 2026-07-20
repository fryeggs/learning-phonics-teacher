import assert from 'node:assert/strict'
import test from 'node:test'

import {
  decodeJwtPayload,
  isTokenExpiringSoon,
} from '../src/utils/tokenExpiry.mjs'

const payloadSegment = 'eyJleHAiOjIwMDAwMDAwMDAsIm1hcmtlciI6IsK-In0'
const token = `header.${payloadSegment}.signature`

test('decodes unpadded UTF-8 Base64URL JWT payloads', () => {
  assert.match(payloadSegment, /[-_]/)
  assert.deepEqual(decodeJwtPayload(token), {
    exp: 2_000_000_000,
    marker: '¾',
  })
})

test('distinguishes healthy and near-expiry access tokens', () => {
  const expiresAt = 2_000_000_000 * 1000

  assert.equal(isTokenExpiringSoon(token, expiresAt - 120_000), false)
  assert.equal(isTokenExpiringSoon(token, expiresAt - 60_000), false)
  assert.equal(isTokenExpiringSoon(token, expiresAt - 30_000), true)
  assert.equal(isTokenExpiringSoon(token, expiresAt + 1), true)
})

test('fails closed for malformed tokens and missing expiration claims', () => {
  const missingExpiration = `header.${Buffer.from('{"sub":"learner"}').toString('base64url')}.signature`

  assert.equal(isTokenExpiringSoon('not-a-jwt'), true)
  assert.equal(isTokenExpiringSoon('header.***.signature'), true)
  assert.equal(isTokenExpiringSoon(missingExpiration), true)
})
