import axios from 'axios'
import { reactive } from 'vue'

const TOKEN_KEY = 'fuel_auth_token'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api',
})

// Перед каждым запросом добавляем токен Djoser в заголовок Authorization.
api.interceptors.request.use(function (config) {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = 'Token ' + token
  }
  return config
})

export const auth = reactive({
  token: localStorage.getItem(TOKEN_KEY) || '',
  user: null,
})

export function saveToken(token) {
  auth.token = token
  if (token) {
    localStorage.setItem(TOKEN_KEY, token)
  } else {
    localStorage.removeItem(TOKEN_KEY)
    auth.user = null
  }
}

export async function loadMe() {
  if (!auth.token) return null
  try {
    const response = await api.get('/auth/users/me/')
    auth.user = response.data
    return response.data
  } catch (error) {
    if (error.response && error.response.status === 401) saveToken('')
    throw error
  }
}

export function errorText(error, fallback) {
  if (!error || !error.response) return 'Сервер недоступен. Проверьте Django и CORS.'
  const data = error.response.data
  if (!data) return fallback || 'Ошибка сервера.'
  if (typeof data === 'string') return data
  if (data.detail) return data.detail
  if (Array.isArray(data.non_field_errors)) return data.non_field_errors.join(' ')

  const parts = []
  for (const field in data) {
    const value = data[field]
    parts.push(field + ': ' + (Array.isArray(value) ? value.join(', ') : value))
  }
  return parts.length ? parts.join(' | ') : (fallback || 'Ошибка запроса.')
}
