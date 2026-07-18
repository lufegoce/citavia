const BASE = '/api'

function getTokens() {
  return JSON.parse(localStorage.getItem('tokens') || 'null')
}

export function setTokens(t) {
  if (t) localStorage.setItem('tokens', JSON.stringify(t))
  else localStorage.removeItem('tokens')
}

async function refresh() {
  const t = getTokens()
  if (!t?.refresh) return false
  const r = await fetch(`${BASE}/token/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh: t.refresh }),
  })
  if (!r.ok) { setTokens(null); return false }
  const data = await r.json()
  setTokens({ ...t, access: data.access })
  return true
}

export async function api(path, options = {}) {
  const call = () => fetch(`${BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(getTokens()?.access ? { Authorization: `Bearer ${getTokens().access}` } : {}),
      ...options.headers,
    },
    body: options.body ? JSON.stringify(options.body) : undefined,
  })
  let res = await call()
  if (res.status === 401 && await refresh()) res = await call()
  if (res.status === 401) { window.location.href = '/login'; throw new Error('Sesión expirada') }
  if (!res.ok) throw new Error((await res.json().catch(() => ({})))?.detail || `Error ${res.status}`)
  return res.status === 204 ? null : res.json()
}

export async function login(username, password) {
  const r = await fetch(`${BASE}/token/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
  if (!r.ok) throw new Error('Usuario o contraseña incorrectos')
  setTokens(await r.json())
  const yo = await api('/me/')
  localStorage.setItem('yo', JSON.stringify(yo))
}

export function usuarioActual() {
  return JSON.parse(localStorage.getItem('yo') || 'null')
}

export async function apiUpload(path, formData) {
  const t = JSON.parse(localStorage.getItem('tokens') || 'null')
  const res = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: t?.access ? { Authorization: `Bearer ${t.access}` } : {},
    body: formData,
  })
  if (!res.ok) {
    const d = await res.json().catch(() => ({}))
    throw new Error(Object.values(d).flat().join(' ') || `Error ${res.status}`)
  }
  return res.json()
}
