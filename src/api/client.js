const BASE = '/api'

const memoryStore = new Map()

const safeStorage = {
  get(key) {
    try {
      return window.localStorage.getItem(key)
    } catch {
      return memoryStore.get(key) ?? null
    }
  },
  set(key, value) {
    try {
      window.localStorage.setItem(key, value)
    } catch {
      memoryStore.set(key, value)
    }
  },
  remove(key) {
    try {
      window.localStorage.removeItem(key)
    } catch {
      memoryStore.delete(key)
    }
  },
}

let token = safeStorage.get('betgo-token') || ''

export function setToken(t) {
  token = t || ''
  if (token) safeStorage.set('betgo-token', token)
  else safeStorage.remove('betgo-token')
}

export function getToken() {
  return token
}

async function request(path, { method = 'GET', body, query } = {}) {
  const url = new URL(BASE + path, window.location.origin)
  if (query) {
    Object.entries(query).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') url.searchParams.set(k, v)
    })
  }
  const headers = { 'Content-Type': 'application/json' }
  if (token) headers.Authorization = `Bearer ${token}`
  const ctrl = new AbortController()
  const timer = setTimeout(() => ctrl.abort(), 15000)
  let res
  try {
    res = await fetch(url, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal: ctrl.signal,
    })
  } catch (e) {
    const err = new Error(e?.name === 'AbortError' ? 'El servidor tardó demasiado en responder' : 'No se pudo conectar con el servidor')
    err.network = true
    throw err
  } finally {
    clearTimeout(timer)
  }
  if (res.status === 204) return null
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const err = new Error(data.error || `Error ${res.status}`)
    err.status = res.status
    err.fields = data.fields
    throw err
  }
  return data
}

export const api = {
  get: (path, query) => request(path, { query }),
  post: (path, body) => request(path, { method: 'POST', body }),
  patch: (path, body) => request(path, { method: 'PATCH', body }),
  del: (path) => request(path, { method: 'DELETE' }),
}

// ---- Helpers de dominio ----

export const auth = {
  login: (email, password) => request('/auth/login', { method: 'POST', body: { email, password } }),
  register: (nombre, email, password, extra = {}) =>
    request('/auth/register', { method: 'POST', body: { nombre, email, password, ...extra } }),
  logout: () => request('/auth/logout', { method: 'POST' }),
  sendSms: (telefono) => request('/auth/sms/send', { method: 'POST', body: { telefono } }),
  verifySms: (codigo) => request('/auth/sms/verify', { method: 'POST', body: { codigo } }),
  recover: (payload) => request('/auth/recover', { method: 'POST', body: payload }),
}

export const xpLabel = (xp) => new Intl.NumberFormat('es-ES').format(Math.round(xp))
