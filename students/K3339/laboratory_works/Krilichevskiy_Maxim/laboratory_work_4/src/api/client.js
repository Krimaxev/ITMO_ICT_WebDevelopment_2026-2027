import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'
const TOKEN_KEY = 'fuel_auth_token'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Перед каждым запросом автоматически подставляем токен Djoser в заголовок Authorization.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token)
  } else {
    localStorage.removeItem(TOKEN_KEY)
  }
}

/**
 * Превращает ответ с ошибкой от Django REST Framework в понятную строку для пользователя.
 */
export function extractApiError(error, fallback = 'Произошла ошибка при обращении к серверу.') {
  if (!error?.response) {
    return 'Сервер недоступен. Проверьте, что запущен Django и настроен CORS.'
  }
  const data = error.response.data
  if (!data) {
    return `${fallback} (HTTP ${error.response.status})`
  }
  if (typeof data === 'string') {
    return data
  }
  if (data.detail) {
    return data.detail
  }
  if (Array.isArray(data.non_field_errors)) {
    return data.non_field_errors.join(' ')
  }
  const parts = []
  for (const [field, messages] of Object.entries(data)) {
    const text = Array.isArray(messages) ? messages.join(', ') : String(messages)
    parts.push(`${field}: ${text}`)
  }
  return parts.length ? parts.join(' | ') : fallback
}
