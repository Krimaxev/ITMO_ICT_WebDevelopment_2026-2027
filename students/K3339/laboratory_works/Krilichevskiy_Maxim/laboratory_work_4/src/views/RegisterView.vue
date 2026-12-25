<template>
  <v-row justify="center" align="center" class="fill-height mt-8">
    <v-col cols="12" sm="8" md="5" lg="4">
      <v-card elevation="3" class="pa-4">
        <v-card-title class="text-h5 text-center mb-1">
          Регистрация
        </v-card-title>
        <v-card-subtitle class="text-center mb-4">
          Создание учётной записи сотрудника
        </v-card-subtitle>

        <v-card-text>
          <v-alert
            v-if="error"
            type="error"
            variant="tonal"
            class="mb-4"
          >
            {{ error }}
          </v-alert>

          <v-form @submit.prevent="submit">
            <v-text-field
              v-model="username"
              label="Логин"
              prepend-inner-icon="mdi-account"
              variant="outlined"
              required
              autocomplete="username"
              class="mb-2"
            />
            <v-text-field
              v-model="email"
              label="Email (необязательно)"
              prepend-inner-icon="mdi-email"
              type="email"
              variant="outlined"
              autocomplete="email"
              class="mb-2"
            />
            <v-text-field
              v-model="password"
              label="Пароль"
              prepend-inner-icon="mdi-lock"
              type="password"
              variant="outlined"
              required
              autocomplete="new-password"
              hint="Минимум 8 символов, не только цифры"
              persistent-hint
              class="mb-3"
            />
            <v-text-field
              v-model="passwordConfirm"
              label="Повторите пароль"
              prepend-inner-icon="mdi-lock-check"
              type="password"
              variant="outlined"
              required
              autocomplete="new-password"
              class="mb-4"
            />
            <v-btn
              type="submit"
              color="primary"
              block
              size="large"
              :loading="loading"
            >
              Создать учётную запись
            </v-btn>
          </v-form>
        </v-card-text>

        <v-card-actions class="justify-center">
          <span class="text-body-2 mr-1">Уже есть аккаунт?</span>
          <v-btn to="/login" variant="text" color="primary" size="small">
            Войти
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { extractApiError } from '@/api/client'
import { register } from '@/stores/auth'

const router = useRouter()

const username = ref('')
const email = ref('')
const password = ref('')
const passwordConfirm = ref('')
const loading = ref(false)
const error = ref('')

async function submit() {
  if (!username.value.trim() || !password.value) {
    error.value = 'Заполните логин и пароль.'
    return
  }
  if (password.value !== passwordConfirm.value) {
    error.value = 'Пароли не совпадают.'
    return
  }
  loading.value = true
  error.value = ''
  try {
    await register({
      username: username.value.trim(),
      email: email.value.trim(),
      password: password.value,
    })
    router.push({ name: 'login', query: { registered: '1' } })
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось зарегистрироваться.')
  } finally {
    loading.value = false
  }
}
</script>
