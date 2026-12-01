import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { authApi } from '../api/services'
import { TOKEN_STORAGE_KEY, USER_STORAGE_KEY } from '../constants/api'
import { USER_ROLES } from '../constants/roles'

export function decodeJwtPayload(token) {
  try {
    const part = token.split('.')[1]
    if (!part) return null
    const base64 = part.replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(base64))
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem(TOKEN_STORAGE_KEY) || '')
  const savedUser = localStorage.getItem(USER_STORAGE_KEY)
  const user = ref(savedUser ? JSON.parse(savedUser) : null)

  const isAuthenticated = computed(() => Boolean(token.value))
  const isAdmin = computed(() => {
    const role = user.value?.role ?? decodeJwtPayload(token.value)?.role
    return role === USER_ROLES.ADMIN
  })

  function setSession(data) {
    token.value = data.access_token
    user.value = data.user
    localStorage.setItem(TOKEN_STORAGE_KEY, data.access_token)
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(data.user))
  }

  async function login(credentials) {
    const data = await authApi.login(credentials)
    setSession(data)
    return data
  }

  async function register(payload) {
    const data = await authApi.register(payload)
    setSession(data)
    return data
  }

  async function fetchMe() {
    if (!token.value) return null
    const me = await authApi.me()
    user.value = me
    localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(me))
    return me
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem(TOKEN_STORAGE_KEY)
    localStorage.removeItem(USER_STORAGE_KEY)
  }

  return {
    token,
    user,
    isAuthenticated,
    isAdmin,
    login,
    register,
    fetchMe,
    logout,
  }
})
