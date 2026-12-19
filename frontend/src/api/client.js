import axios from 'axios'

export const TOKEN_KEY = 'starclass_token'
export const USER_KEY = 'starclass_user'

// Centralised API base URL. All requests go through this Axios instance so the
// JWT interceptor and unified error handling apply everywhere.
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5050/api',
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
