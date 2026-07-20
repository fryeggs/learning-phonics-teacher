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
  const [api, tokenExpiry] = await Promise.all([
    source('../src/services/api.ts'),
    source('../src/utils/tokenExpiry.mjs'),
  ])

  assert.match(api, /const refreshApi = axios\.create/)
  assert.match(api, /refreshApi\.post\('\/auth\/refresh'/)
  assert.match(api, /error\.config\._retry/)
  assert.match(api, /!error\.config\?\._retry/)
  assert.match(api, /!error\.config\?\.url\?\.includes\('\/auth\/refresh'\)/)
  assert.match(api, /import \{ isTokenExpiringSoon \} from '@\/utils\/tokenExpiry\.mjs'/)
  assert.doesNotMatch(api, /atob\(/)
  assert.match(tokenExpiry, /replace\(\/-\/g, '\+'\)/)
  assert.match(tokenExpiry, /replace\(\/_\/g, '\/'\)/)
  assert.match(tokenExpiry, /padEnd\(/)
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
  const [runner, learningStore, authStore, rules] = await Promise.all([
    source('../src/utils/asyncAction.ts'),
    source('../src/stores/learning.ts'),
    source('../src/stores/auth.ts'),
    source('../src/views/Rules.vue'),
  ])

  assert.match(runner, /activeTrackedRequests \+= 1/)
  assert.match(runner, /activeTrackedRequests > 0/)
  assert.match(runner, /request === latestRequest/)
  assert.match(learningStore, /createAsyncActionRunner\(isLoading, error\)/)
  assert.match(authStore, /createAsyncActionRunner\(isLoading, error\)/)
  assert.doesNotMatch(authStore, /isLoading\.value = true/)
  assert.match(learningStore, /searchRequestSequence/)
  assert.match(learningStore, /analysisRequestSequence/)
  assert.match(learningStore, /request === searchRequestSequence/)
  assert.match(learningStore, /request === analysisRequestSequence/)
  assert.match(rules, /clearSearchState/)
})
