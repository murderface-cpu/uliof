import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// Request interceptor - attach JWT
api.interceptors.request.use(
  (config) => {
    const auth = useAuthStore()
    if (auth.accessToken) {
      config.headers = config.headers || {}
      config.headers.Authorization = `Bearer ${auth.accessToken}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor - handle 401 by refreshing once
let isRefreshing = false
let pendingQueue = []

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config || {}
    const status = error.response?.status
    if (status === 401 && !original._retry) {
      original._retry = true
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          pendingQueue.push({ resolve, reject, config: original })
        })
      }
      isRefreshing = true
      try {
        const auth = useAuthStore()
        const ok = await auth.refreshAccessToken()
        isRefreshing = false
        pendingQueue.forEach(({ resolve, reject, config }) => {
          if (ok) resolve(api(config))
          else reject(error)
        })
        pendingQueue = []
        if (ok) return api(original)
      } catch (e) {
        isRefreshing = false
        pendingQueue = []
        return Promise.reject(error)
      }
    }
    return Promise.reject(error)
  }
)

export default api
