import { API_BASE_URL, TOKEN_STORAGE_KEY, USER_STORAGE_KEY } from '../constants/api'

function buildQuery(params = {}) {
  const entries = Object.entries(params).filter(
    ([, v]) => v !== undefined && v !== null && v !== ''
  )
  if (!entries.length) return ''
  const searchParams = new URLSearchParams()
  for (const [k, v] of entries) {
    searchParams.append(k, String(v))
  }
  return `?${searchParams.toString()}`
}

async function request(path, { method = 'GET', body, params } = {}) {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY)
  const headers = {}
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }
  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  const res = await fetch(`${API_BASE_URL}${path}${buildQuery(params)}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })

  if (res.status === 401) {
    localStorage.removeItem(TOKEN_STORAGE_KEY)
    localStorage.removeItem(USER_STORAGE_KEY)
    if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
      window.location.href = '/login'
    }
  }

  if (!res.ok) {
    let message = 'Помилка запиту'
    try {
      const err = await res.json()
      message = err.detail || message
    } catch {
      message = res.statusText || message
    }
    throw new Error(message)
  }

  if (res.status === 204) return null
  return res.json()
}

export const http = {
  get: (path, params) => request(path, { method: 'GET', params }),
  post: (path, body, params) => request(path, { method: 'POST', body, params }),
  patch: (path, body, params) => request(path, { method: 'PATCH', body, params }),
  delete: (path, params) => request(path, { method: 'DELETE', params }),
}
