import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api, auth as authApi, setToken, getToken } from '../api/client.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [booting, setBooting] = useState(true)

  const refreshUser = useCallback(async () => {
    const me = await api.get('/me')
    setUser(me)
    return me
  }, [])

  useEffect(() => {
    if (!getToken()) {
      setBooting(false)
      return
    }
    refreshUser()
      .catch(() => setToken(''))
      .finally(() => setBooting(false))
  }, [refreshUser])

  useEffect(() => {
    if (user?.tema) document.documentElement.dataset.theme = user.tema
  }, [user?.tema])

  const login = useCallback(async (email, password) => {
    const data = await authApi.login(email, password)
    setToken(data.token)
    setUser(data.user)
    return data.user
  }, [])

  const register = useCallback(async (nombre, email, password, extra = {}) => {
    const data = await authApi.register(nombre, email, password, extra)
    setToken(data.token)
    setUser(data.user)
    return data.user
  }, [])

  const logout = useCallback(async () => {
    try {
      await authApi.logout()
    } catch {
      // La sesión local se cierra igualmente.
    }
    setToken('')
    setUser(null)
  }, [])

  return (
    <AuthContext.Provider value={{ user, setUser, booting, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth requiere AuthProvider')
  return ctx
}

export function useApi(path, deps = []) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const reload = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const d = await api.get(path)
      setData(d)
      return d
    } catch (e) {
      setError(e)
      throw e
    } finally {
      setLoading(false)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, ...deps])

  useEffect(() => {
    reload().catch(() => {})
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [reload])

  return { data, loading, error, reload, setData }
}
