import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import { tanstackRouter } from '@tanstack/router-vite-plugin'

export default defineConfig(({ mode }) => {
  // loadEnv with '' prefix loads all vars (not just VITE_*)
  const env = loadEnv(mode, process.cwd(), '')

  return {
    plugins: [tanstackRouter(), react()],
    server: {
      port: 5173,
      host: true,
      watch: {
        // Docker on macOS doesn't forward inotify events — polling ensures
        // Vite detects file changes and re-compiles the affected modules.
        usePolling: true,
        interval: 300,
      },
      proxy: {
        '/api': {
          // Docker: set API_TARGET=http://backend:8000 in environment
          // Local dev: defaults to http://localhost:8003
          target: env.API_TARGET || 'http://localhost:8003',
          changeOrigin: true,
        },
        // Proxy seller-uploaded static images through to the backend
        '/static': {
          target: env.API_TARGET || 'http://localhost:8003',
          changeOrigin: true,
        },
      },
    },
  }
})
