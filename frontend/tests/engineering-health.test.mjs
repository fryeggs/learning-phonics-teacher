import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const source = (path) => readFile(new URL(path, import.meta.url), 'utf8')

test('frontend registers only used Element Plus components and local icons', async () => {
  const main = await source('../src/main.ts')

  assert.doesNotMatch(main, /import ElementPlus from 'element-plus'/)
  assert.doesNotMatch(main, /\* as ElementPlusIconsVue/)
  assert.doesNotMatch(main, /app\.use\(ElementPlus\)/)
  for (const component of ['ElAlert', 'ElButton', 'ElCollapse', 'ElDropdown', 'ElInput', 'ElRadio', 'ElSlider', 'ElSwitch', 'ElTabs']) {
    assert.match(main, new RegExp(component))
  }
})

test('Vue DevTools is enabled only for development builds', async () => {
  const vite = await source('../vite.config.ts')

  assert.match(vite, /mode === 'development'/)
  assert.doesNotMatch(vite, /plugins:\s*\[\s*vue\(\),\s*vueDevTools\(\)/s)
})

test('token refresh uses an interceptor-free client and retries once', async () => {
  const api = await source('../src/services/api.ts')

  assert.match(api, /const refreshApi = axios\.create/)
  assert.match(api, /refreshApi\.post\('\/auth\/refresh'/)
  assert.match(api, /error\.config\._retry/)
  assert.match(api, /!error\.config\?\._retry/)
  assert.match(api, /!error\.config\?\.url\?\.includes\('\/auth\/refresh'\)/)
})

test('frontend API surface contains no unused Hanzi clients', async () => {
  const api = await source('../src/services/api.ts')

  for (const legacy of ['charactersAPI', 'learningAPI', 'studySessionAPI', 'progressAPI', 'achievementsAPI', 'testApi']) {
    assert.doesNotMatch(api, new RegExp(`export const ${legacy}`))
  }
  assert.doesNotMatch(api, /127\.0\.0\.1:8000/)
})

test('router exposes no legacy recycle bin or achievement pages', async () => {
  const router = await source('../src/router/index.ts')

  for (const legacy of ['RecycleBin', 'Achievements', '/recycle-bin', '/achievements']) {
    assert.doesNotMatch(router, new RegExp(legacy))
  }
})

test('parallel learning requests keep loading visible and stale searches cannot overwrite new results', async () => {
  const store = await source('../src/stores/learning.ts')
  const rules = await source('../src/views/Rules.vue')

  assert.match(store, /activeRequests \+= 1/)
  assert.match(store, /activeRequests > 0/)
  assert.match(store, /searchRequestSequence/)
  assert.match(store, /analysisRequestSequence/)
  assert.match(store, /request === searchRequestSequence/)
  assert.match(store, /request === analysisRequestSequence/)
  assert.match(rules, /clearSearchState/)
})

test('protected pages explain service failures and provide a retry action', async () => {
  const api = await source('../src/services/api.ts')
  const store = await source('../src/stores/learning.ts')
  const dashboard = await source('../src/views/Dashboard.vue')
  const study = await source('../src/views/Study.vue')
  const progress = await source('../src/views/Progress.vue')
  const admin = await source('../src/views/AdminUsers.vue')

  assert.match(api, /export const getApiErrorMessage/)
  assert.match(api, /学习服务暂时不可用/)
  assert.match(api, /无法连接学习服务/)
  assert.match(store, /getApiErrorMessage\(err, fallback\)/)
  for (const page of [dashboard, study, progress, admin]) {
    assert.match(page, /重新加载/)
  }
})

test('local development survives a missing project virtual environment', async () => {
  const vite = await source('../vite.config.ts')

  assert.match(vite, /VITE_PYTHON_BIN/)
  assert.match(vite, /existsSync\(projectPython\)/)
  assert.match(vite, /worker\.on\('error'/)
  assert.match(vite, /本地后端不可用/)
})
