import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import api, { TOKEN_KEY, USER_KEY } from '../api/client'

const AuthContext = createContext(null)

function readStoredUser() {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(readStoredUser)
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY))
  const [initializing, setInitializing] = useState(() => Boolean(localStorage.getItem(TOKEN_KEY)))

  const clearAuth = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
    setToken(null)
    setUser(null)
  }, [])

  const persistAuth = useCallback((newToken, newUser) => {
    localStorage.setItem(TOKEN_KEY, newToken)
    localStorage.setItem(USER_KEY, JSON.stringify(newUser))
    setToken(newToken)
    setUser(newUser)
  }, [])

  // Restore the session on first load by validating the stored token with /auth/me.
  useEffect(() => {
    let active = true
    const storedToken = localStorage.getItem(TOKEN_KEY)
    if (!storedToken) {
      setInitializing(false)
      return undefined
    }
    api
      .get('/auth/me')
      .then((res) => {
        if (!active) return
        setUser(res.data)
        localStorage.setItem(USER_KEY, JSON.stringify(res.data))
      })
      .catch(() => {
        if (active) clearAuth()
      })
      .finally(() => {
        if (active) setInitializing(false)
      })
    return () => {
      active = false
    }
  }, [clearAuth])

  const login = useCallback(
    async (credentials) => {
      const res = await api.post('/auth/login', credentials)
      persistAuth(res.data.token, res.data.user)
      return res.data.user
    },
    [persistAuth],
  )

  const register = useCallback(
    async (payload) => {
      const res = await api.post('/auth/register', payload)
      persistAuth(res.data.token, res.data.user)
      return res.data.user
    },
    [persistAuth],
  )

  const logout = useCallback(async () => {
    try {
      if (localStorage.getItem(TOKEN_KEY)) await api.post('/auth/logout')
    } catch {
      // Even if the server is unreachable, the local session must be cleared.
    } finally {
      clearAuth()
    }
  }, [clearAuth])

  const refreshUser = useCallback(async () => {
    const res = await api.get('/auth/me')
    setUser(res.data)
    localStorage.setItem(USER_KEY, JSON.stringify(res.data))
    return res.data
  }, [])

  const updateUser = useCallback((newUser) => {
    setUser(newUser)
    localStorage.setItem(USER_KEY, JSON.stringify(newUser))
  }, [])

  const value = useMemo(
    () => ({
      user,
      token,
      initializing,
      isAuthenticated: Boolean(user && token),
      login,
      register,
      logout,
      refreshUser,
      updateUser,
    }),
    [user, token, initializing, login, register, logout, refreshUser, updateUser],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
