import { reactive } from 'vue'
import { api, getStoredToken, setStoredToken } from '@/api/client'

// Простое реактивное хранилище авторизации на базе Vue reactive().
export const authState = reactive({
  token: getStoredToken(),
  user: null,
  loadingUser: false,
})

export function isAuthenticated() {
  return Boolean(authState.token)
}

export async function fetchCurrentUser() {
  if (!authState.token) {
    authState.user = null
    return null
  }
  authState.loadingUser = true
  try {
    const { data } = await api.get('/auth/users/me/')
    authState.user = data
    return data
  } catch (err) {
    if (err?.response?.status === 401) {
      clearAuth()
    }
    throw err
  } finally {
    authState.loadingUser = false
  }
}

export async function login(username, password) {
  const { data } = await api.post('/auth/token/login/', { username, password })
  authState.token = data.auth_token
  setStoredToken(data.auth_token)
  await fetchCurrentUser()
}

export async function register({ username, password, email = '' }) {
  await api.post('/auth/users/', { username, password, email })
}

export async function updateProfile(payload) {
  const { data } = await api.patch('/auth/users/me/', payload)
  authState.user = data
  return data
}

export async function changePassword(currentPassword, newPassword) {
  await api.post('/auth/users/set_password/', {
    current_password: currentPassword,
    new_password: newPassword,
  })
}

export async function logout() {
  try {
    if (authState.token) {
      await api.post('/auth/token/logout/')
    }
  } catch {
    // Даже если токен уже недействителен на сервере, локально сессию очищаем.
  } finally {
    clearAuth()
  }
}

export function clearAuth() {
  authState.token = ''
  authState.user = null
  setStoredToken('')
}
