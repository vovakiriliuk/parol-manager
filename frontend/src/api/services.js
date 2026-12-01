import { http } from './http'

export const authApi = {
  login: (data) => http.post('/auth/login', data),
  register: (data) => http.post('/auth/register', data),
  me: () => http.get('/auth/me'),
}

export const sourcesApi = {
  list: (params) => http.get('/sources', params),
  create: (data) => http.post('/sources', data),
  update: (id, data) => http.patch(`/sources/${id}`, data),
  remove: (id) => http.delete(`/sources/${id}`),
  passwords: (id, params) => http.get(`/sources/${id}/passwords`, params),
}

export const passwordsApi = {
  list: (params) => http.get('/passwords', params),
  create: (data) => http.post('/passwords', data),
  update: (id, data) => http.patch(`/passwords/${id}`, data),
  remove: (id) => http.delete(`/passwords/${id}`),
  generate: (length = 16) => http.post('/passwords/generate', undefined, { length }),
  bulkGenerate: (userId) => http.post(`/passwords/bulk-generate/${userId}`),
  accesses: (id, params) => http.get(`/passwords/${id}/accesses`, params),
  grantAccess: (id, userId) => http.post(`/passwords/${id}/accesses`, { user_id: userId }),
  revokeAccess: (id, userId) => http.delete(`/passwords/${id}/accesses/${userId}`),
}

export const clientsApi = {
  list: (params) => http.get('/clients', params),
  create: (data) => http.post('/clients', data),
  update: (id, data) => http.patch(`/clients/${id}`, data),
  remove: (id) => http.delete(`/clients/${id}`),
  passwords: (id, params) => http.get(`/clients/${id}/passwords`, params),
}

export const usersApi = {
  list: (params) => http.get('/users', params),
  get: (id) => http.get(`/users/${id}`),
  create: (data) => http.post('/users', data),
  update: (id, data) => http.patch(`/users/${id}`, data),
  remove: (id) => http.delete(`/users/${id}`),
  passwords: (id, params) => http.get(`/users/${id}/passwords`, params),
  grantPasswords: (id, passwordIds) =>
    http.post(`/users/${id}/accesses/passwords`, { password_ids: passwordIds }),
  grantClient: (id, clientId, passwordIds = null) =>
    http.post(
      `/users/${id}/accesses/clients/${clientId}`,
      passwordIds ? { password_ids: passwordIds } : undefined
    ),
  revokePassword: (id, passwordId) =>
    http.delete(`/users/${id}/accesses/passwords/${passwordId}`),
  revokeClient: (id, clientId) =>
    http.delete(`/users/${id}/accesses/clients/${clientId}`),
}
