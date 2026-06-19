import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'node:path'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  return {
    plugins: [vue()],
    resolve: {
      alias: { '@': path.resolve(__dirname, 'src') },
    },
    server: {
      port: 5173,
      host: true,
      proxy: {
        '/api': {
          target: env.VITE_API_BASE_URL_INTERNAL || 'http://localhost:8000',
          changeOrigin: true,
        },
        '/media': {
          target: env.VITE_API_BASE_URL_INTERNAL || 'http://localhost:8000',
          changeOrigin: true,
        },
      },
    },
    build: {
      outDir: 'dist',
      sourcemap: false,
      chunkSizeWarningLimit: 1000,
      rollupOptions: {
        output: {
          manualChunks: {
            'vendor-vue': ['vue', 'vue-router', 'pinia'],
            'vendor-charts': ['chart.js', 'vue-chartjs'],
            'vendor-leaflet': ['leaflet'],
            'vendor-forms': ['vee-validate', 'yup'],
          },
        },
      },
    },
  }
})
