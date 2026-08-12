import { fileURLToPath, URL } from 'node:url'
import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { createInterface } from 'node:readline'

import { defineConfig, loadEnv, type Plugin, type PluginOption } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

const unavailableResponse = {
  status: 503,
  headers: { 'content-type': 'application/json' },
  body: '{"detail":"本地后端不可用，请检查 Python 环境或设置 VITE_PYTHON_BIN"}',
}

const localApiPlugin = (python: string): Plugin => ({
  name: 'local-fastapi-worker',
  configureServer(server) {
    const backendDir = fileURLToPath(new URL('../backend/', import.meta.url))
    const worker = spawn(python, ['scripts/local_api_worker.py'], {
      cwd: backendDir,
      stdio: ['pipe', 'pipe', 'inherit'],
    })
    const pending = new Map<string, (response: any) => void>()
    let sequence = 0
    let workerAvailable = true

    const stopWorker = () => {
      workerAvailable = false
      for (const resolve of pending.values()) resolve(unavailableResponse)
      pending.clear()
    }

    createInterface({ input: worker.stdout }).on('line', (line) => {
      const response = JSON.parse(line)
      pending.get(response.id)?.(response)
      pending.delete(response.id)
    })

    worker.on('error', () => {
      server.config.logger.error(`本地后端启动失败：无法运行 ${python}`)
      stopWorker()
    })
    worker.on('exit', stopWorker)
    worker.stdin.on('error', stopWorker)

    server.httpServer?.once('close', () => worker.kill())
    server.middlewares.use((request, response, next) => {
      if (!request.url?.startsWith('/api') && !['/health', '/ready'].includes(request.url || '')) {
        next()
        return
      }

      if (!workerAvailable) {
        response.statusCode = unavailableResponse.status
        response.setHeader('content-type', unavailableResponse.headers['content-type'])
        response.end(unavailableResponse.body)
        return
      }

      const chunks: Buffer[] = []
      request.on('data', (chunk) => chunks.push(Buffer.from(chunk)))
      request.on('end', async () => {
        const id = String(++sequence)
        const workerResponse = await new Promise<any>((resolve) => {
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
  const projectPython = fileURLToPath(new URL('../venv/bin/python', import.meta.url))
  const python = env.VITE_PYTHON_BIN || (existsSync(projectPython) ? projectPython : 'python3')
  if (mode === 'development') plugins.push(vueDevTools())
  if (embeddedBackend) plugins.push(localApiPlugin(python))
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
