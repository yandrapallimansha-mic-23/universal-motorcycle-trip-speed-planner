import react from '@vitejs/plugin-react'
import { dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig, loadEnv } from 'vite'

export default defineConfig(({ mode }) => {
  const projectRoot = dirname(fileURLToPath(import.meta.url))
  const env = loadEnv(mode, projectRoot, '')
  if (mode === 'production' && !env.VITE_API_BASE_URL) {
    throw new Error('VITE_API_BASE_URL must be set for production builds.')
  }
  return {
    plugins: [react()],
  }
})
