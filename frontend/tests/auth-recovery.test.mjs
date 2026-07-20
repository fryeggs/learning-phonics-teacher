import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const source = (path) => readFile(new URL(path, import.meta.url), 'utf8')

test('login exposes a complete password recovery path', async () => {
  const [login, forgot, reset, router, api] = await Promise.all([
    source('../src/views/Login.vue'),
    source('../src/views/ForgotPassword.vue'),
    source('../src/views/ResetPassword.vue'),
    source('../src/router/index.ts'),
    source('../src/services/api.ts'),
  ])

  assert.match(login, /用户名或邮箱/)
  assert.match(login, /to="\/forgot-password"/)
  assert.match(login, /大写锁定已开启/)
  assert.match(router, /path: '\/forgot-password'/)
  assert.match(router, /path: '\/reset-password'/)
  assert.match(forgot, /发送重置申请/)
  assert.match(reset, /至少 12 个字符/)
  assert.match(api, /post\('\/auth\/forgot-password'/)
  assert.match(api, /post\('\/auth\/reset-password'/)
})

test('refresh token stays out of browser storage and uses credentials cookies', async () => {
  const [api, auth] = await Promise.all([
    source('../src/services/api.ts'),
    source('../src/stores/auth.ts'),
  ])

  assert.match(api, /withCredentials:\s*true/)
  assert.match(api, /refreshApi\.post\('\/auth\/refresh'\)/)
  assert.match(api, /refreshApi\.post\('\/auth\/logout'\)/)
  assert.doesNotMatch(api, /localStorage\.(?:getItem|setItem|removeItem)\('refresh_token'/)
  assert.doesNotMatch(api, /localStorage\.(?:getItem|setItem)\('access_token'/)
  assert.doesNotMatch(auth, /setRefreshToken/)
})

test('administrator console surfaces pending recovery requests', async () => {
  const [admin, temporaryPasswordForm, api] = await Promise.all([
    source('../src/views/AdminUsers.vue'),
    source('../src/components/TemporaryPasswordForm.vue'),
    source('../src/services/api.ts'),
  ])

  assert.match(admin, /忘记密码申请/)
  assert.match(admin, /设置临时密码/)
  assert.match(admin, /TemporaryPasswordForm/)
  assert.match(temporaryPasswordForm, /minlength="12"/)
  assert.match(admin, /listPasswordResetRequests/)
  assert.match(api, /\/admin\/password-reset-requests/)
})
