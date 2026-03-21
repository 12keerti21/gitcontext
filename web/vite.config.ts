import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  base: '/',
  build: {
    // On Vercel (VERCEL=1) build to web/dist — served as static by Vercel CDN.
    // Locally, build to git_context/web/static — served by FastAPI via `git-context serve`.
    outDir: process.env.VERCEL ? 'dist' : '../git_context/web/static',
    emptyOutDir: true,
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:3000',
        changeOrigin: true,
      },
    },
  },
})
