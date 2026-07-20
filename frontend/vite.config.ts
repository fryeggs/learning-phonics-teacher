import { fileURLToPath, URL } from 'node:url'
import { spawn } from 'node:child_process'
import { createInterface } from 'node:readline'

import { defineConfig, loadEnv, type Plugin, type PluginOption } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

interface LocalApiPayload {
  status: number
  headers: Record<string, unknown>
  body: string
}

interface LocalApiResponse extends LocalApiPayload {
  id: string
}

const localApiPlugin = (): Plugin => ({
  name: 'local-fastapi-worker',
  configureServer(server) {
    const backendDir = fileURLToPath(new URL('../backend/', import.meta.url))
    const python = fileURLToPath(new URL('../venv/bin/python', import.meta.url))
    const worker = spawn(python, ['scripts/local_api_worker.py'], {
      cwd: backendDir,
      stdio: ['pipe', 'pipe', 'inherit'],
    })
    const pending = new Map<string, (response: LocalApiPayload) => void>()
    let sequence = 0

    createInterface({ input: worker.stdout }).on('line', (line) => {
      const response = JSON.parse(line) as LocalApiResponse
      pending.get(response.id)?.(response)
      pending.delete(response.id)
    })

    worker.on('exit', () => {
      for (const resolve of pending.values()) {
        resolve({ status: 503, headers: { 'content-type': 'application/json' }, body: '{"detail":"本地后端已停止"}' })
      }
      pending.clear()
    })

    server.httpServer?.once('close', () => worker.kill())
    server.middlewares.use((request, response, next) => {
      if (!request.url?.startsWith('/api') && request.url !== '/health') {
        next()
        return
      }

      const chunks: Buffer[] = []
      request.on('data', (chunk) => chunks.push(Buffer.from(chunk)))
      request.on('end', async () => {
        const id = String(++sequence)
        const workerResponse = await new Promise<LocalApiPayload>((resolve) => {
          pending.set(id, resolve)
          worker.stdin.write(JSON.stringify({
            id,
            method: request.method || 'GET',
            path: request.url,
            headers: request.headers,
            body: Buffer.concat(chunks).toString('utf8'),
          }) + '\n')
        })
        response.statusCode = workerResponse.status
        for (const [name, value] of Object.entries(workerResponse.headers || {})) {
          if (!['content-length', 'content-encoding', 'transfer-encoding', 'connection'].includes(name.toLowerCase())) {
            response.setHeader(name, String(value))
          }
        }
        response.end(workerResponse.body)
      })
    })
  },
})

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const plugins: PluginOption[] = [vue()]
  const embeddedBackend = mode === 'development' && env.VITE_EMBED_BACKEND !== 'false'
  if (mode === 'development') plugins.push(vueDevTools())
  if (embeddedBackend) plugins.push(localApiPlugin())
  return {
    plugins,
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url))
      },
    },
    server: embeddedBackend ? undefined : {
      proxy: {
        '/api': {
          target: env.VITE_BACKEND_PROXY_TARGET || 'http://127.0.0.1:8000',
          changeOrigin: true,
        },
      },
    },
  }
})
