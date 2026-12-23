import axios from 'axios'

export const TOKEN_KEY = 'starclass_token'
export const USER_KEY = 'starclass_user'

// Centralised API base URL. All requests go through this Axios instance so the
// JWT interceptor and unified error handling apply everywhere.
// When VITE_API_BASE_URL is not set, derive the API host from the current page so
// the same build works on a laptop (127.0.0.1) and on phones/tablets over Wi-Fi/LAN.
function resolveApiBaseUrl() {
  const configured = (import.meta.env.VITE_API_BASE_URL || '').trim()
  if (configured) return configured.replace(/\/$/, '')
  if (typeof window !== 'undefined' && window.location?.hostname) {
    return `${window.location.protocol}//${window.location.hostname}:5050/api`
  }
  return 'http://127.0.0.1:5050/api'
}

export const API_BASE_URL = resolveApiBaseUrl()

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 25000,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

function isAuthEndpoint(url = '') {
  return ['/auth/login', '/auth/register', '/auth/me'].some((path) => url.includes(path))
}

api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const status = error.response?.status
    const payload = error.response?.data
    let message = payload?.message
    if (!message) {
      if (error.code === 'ECONNABORTED') message = 'The request timed out. Please try again.'
      else if (!error.response) message = 'Unable to reach the server. Make sure the backend is running on port 5050.'
      else message = 'Something went wrong. Please try again.'
    }
    if (status === 401 && !isAuthEndpoint(error.config?.url)) {
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(USER_KEY)
      if (!window.location.pathname.startsWith('/login')) {
        const next = encodeURIComponent(window.location.pathname + window.location.search)
        window.location.href = `/login?expired=1&next=${next}`
      }
    }
    return Promise.reject({
      message,
      status,
      code: payload?.code,
      data: payload?.data,
    })
  },
)

export default api
