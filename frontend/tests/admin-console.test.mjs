import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const source = (path) => readFile(new URL(path, import.meta.url), 'utf8')

test('authenticated root visits redirect to the learning dashboard', async () => {
  const [main, router] = await Promise.all([
    source('../src/main.ts'),
    source('../src/router/index.ts'),
  ])

  assert.match(main, /await authStore\.initializeAuth\(\)[\s\S]*app\.use\(router\)/)
  assert.match(router, /to\.path === '\/'[\s\S]*authStore\.isAuthenticated[\s\S]*dashboard/)
})

test('administrator console is role guarded and exposes account actions', async () => {
  const [auth, router, layout, api, admin] = await Promise.all([
    source('../src/stores/auth.ts'),
    source('../src/router/index.ts'),
    source('../src/components/AppLayout.vue'),
    source('../src/services/api.ts'),
    source('../src/views/AdminUsers.vue'),
  ])

  assert.match(auth, /is_admin:\s*boolean/)
  assert.match(router, /path: '\/admin\/users'/)
  assert.match(router, /requiresAdmin/)
  assert.match(layout, /authStore\.user\?\.is_admin/)
  assert.match(layout, /账号管理/)
  assert.match(api, /adminAPI/)
  assert.match(api, /resetPassword/)
  assert.match(api, /setActive/)
  assert.match(api, /setAdmin/)
  assert.match(api, /deleteUser:[\s\S]*api\.delete\(`\/admin\/users\/\$\{userId\}`\)/)
  assert.match(admin, /搜索账号/)
  assert.match(admin, /重置密码/)
  assert.match(admin, /永久删除/)
  assert.match(admin, /ElMessageBox\.prompt/)
  assert.match(admin, /请输入用户名/)
  assert.match(admin, /value === account\.username/)
  assert.match(admin, /adminAPI\.deleteUser\(account\.id\)/)
  assert.match(admin, /await loadUsers\(\)/)
  assert.match(admin, /停用账号/)
  assert.match(admin, /管理员权限/)
  assert.equal(admin.match(/createGenerationGuard\(\)/g)?.length, 2)
  assert.match(admin, /if \(!accountListGeneration\.isCurrent\(request\)\) return/)
  assert.match(admin, /if \(accountListGeneration\.isCurrent\(request\)\) loading\.value = false/)
  assert.match(admin, /if \(resetListGeneration\.isCurrent\(request\)\) resetRequests\.value = response\.data/)
  assert.match(admin, /onUnmounted\(\(\) => \{[\s\S]*accountListGeneration\.advance\(\)[\s\S]*resetListGeneration\.advance\(\)/)
  assert.doesNotMatch(admin, /savingId\.value/)
  assert.match(admin, /const savingIds = ref<ReadonlySet<number>>/)
  assert.match(admin, /if \(!startSaving\(accountId\)\) return/)
  assert.match(admin, /remaining\.delete\(accountId\)/)
  assert.match(admin, /finally \{\s*finishSaving\(accountId\)/s)
})

test('development server can call FastAPI without a second listening port', async () => {
  const [vite, start] = await Promise.all([
    source('../vite.config.ts'),
    source('../../start_dev.sh'),
  ])

  assert.match(vite, /localApiPlugin/)
  assert.match(vite, /local_api_worker\.py/)
  assert.match(vite, /server\.middlewares\.use/)
  assert.match(start, /VITE_EMBED_BACKEND=true/)
  assert.match(start, /--port 5174/)
  assert.match(start, /127\.0\.0\.1:5174\/health/)
  assert.doesNotMatch(start, /python app\/main\.py/)
})
