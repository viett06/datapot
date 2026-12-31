import { fileURLToPath } from 'node:url'
import vue from '@vitejs/plugin-vue'
import { defineConfig, loadEnv } from 'vite'

const projectRoot = fileURLToPath(new URL('../', import.meta.url))

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, projectRoot, ['STUDYCARE_', 'API_V1_PREFIX'])
  const proxy = {
    '/gateway/': {
      target: `http://127.0.0.1:${env.STUDYCARE_API_PORT || 8010}`,
      rewrite: (path) => path.replace(/^\/gateway/, env.API_V1_PREFIX || '/api/v1'),
    },
  }
  return {
    plugins: [vue()],
    server: { host: '127.0.0.1', port: Number(env.STUDYCARE_DEV_PORT || 5181), proxy },
    preview: { host: '127.0.0.1', port: 4181, proxy },
  }
})
