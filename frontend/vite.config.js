import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// StarClass frontend is a standalone SPA that talks to the Flask REST API.
// The backend base URL is configured through VITE_API_BASE_URL (see .env.example).
export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
  },
  preview: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    chunkSizeWarningLimit: 1600,
  },
})
