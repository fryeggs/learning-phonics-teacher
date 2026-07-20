import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const read = (path) => readFile(new URL(`../${path}`, import.meta.url), 'utf8')

test('manifest exposes a Chinese standalone learning app with install icons', async () => {
  const manifest = JSON.parse(await read('public/manifest.webmanifest'))

  assert.equal(manifest.name, '自然拼读英语老师')
  assert.equal(manifest.lang, 'zh-CN')
  assert.equal(manifest.display, 'standalone')
  assert.equal(manifest.start_url, '/')
  assert.equal(manifest.scope, '/')
  assert.deepEqual(
    manifest.icons.map(({ sizes, type }) => ({ sizes, type })),
    [
      { sizes: '192x192', type: 'image/png' },
      { sizes: '512x512', type: 'image/png' },
    ],
  )
})

test('page advertises the manifest and registers the service worker', async () => {
  const [html, main] = await Promise.all([read('index.html'), read('src/main.ts')])

  assert.match(html, /rel="manifest" href="\/manifest\.webmanifest"/)
  assert.match(html, /name="theme-color"/)
  assert.match(main, /serviceWorker\.register\('\/service-worker\.js'/)
  assert.match(main, /updateViaCache: 'none'/)
})

test('service worker caches the shell and audio but keeps APIs network only', async () => {
  const worker = await read('public/service-worker.js')

  assert.match(worker, /const CACHE_VERSION =/)
  assert.match(worker, /request\.mode === 'navigate'/)
  assert.match(worker, /url\.pathname\.startsWith\('\/api\/'\)/)
  assert.match(worker, /fetch\(request\)/)
  assert.match(worker, /url\.pathname\.startsWith\('\/audio\/'\)/)
  assert.match(worker, /caches\.delete/)
  assert.match(worker, /skipWaiting/)
})

test('open tabs can detect and offer a newly deployed build', async () => {
  const [layout, monitor, dockerfile, nginx, serverNginx] = await Promise.all([
    read('src/components/AppLayout.vue'),
    read('src/composables/useAppUpdateMonitor.ts'),
    read('Dockerfile'),
    read('nginx.conf'),
    read('nginx.server.conf'),
  ])

  assert.match(layout, /useAppUpdateMonitor/)
  assert.match(layout, /VITE_APP_BUILD_ID/)
  assert.match(monitor, /version\.json/)
  assert.match(monitor, /document\.visibilityState !== 'visible'/)
  assert.match(monitor, /\|\| activeController/)
  assert.match(monitor, /signal: controller\.signal/)
  assert.match(monitor, /activeController\?\.abort\(\)/)
  assert.match(layout, /刷新到新版本/)
  assert.match(dockerfile, /VITE_APP_BUILD_ID/)
  assert.match(nginx, /location = \/version\.json/)
  assert.match(serverNginx, /location = \/version\.json/)
})
