<template>
  <v-row justify="center" align="center" class="fill-height mt-8">
    <v-col cols="12" sm="8" md="5" lg="4">
      <v-card elevation="3" class="pa-4">
        <v-card-title class="text-h5 text-center mb-1">
          <v-icon color="primary" class="mr-2">mdi-gas-station</v-icon>
          Учёт ГСМ
        </v-card-title>
        <v-card-subtitle class="text-center mb-4">
          Вход сотрудника в систему
        </v-card-subtitle>

        <v-card-text>
          <v-alert
            v-if="justRegistered"
            type="success"
            variant="tonal"
            class="mb-4"
            closable
          >
            Учётная запись создана. Войдите под своим логином и паролем.
          </v-alert>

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
              v-model="password"
              label="Пароль"
              prepend-inner-icon="mdi-lock"
              type="password"
              variant="outlined"
              required
              autocomplete="current-password"
              class="mb-4"
            />
            <v-btn
              type="submit"
              color="primary"
              block
              size="large"
              :loading="loading"
            >
              Войти
            </v-btn>
          </v-form>
        </v-card-text>

        <v-card-actions class="justify-center">
          <span class="text-body-2 mr-1">Нет учётной записи?</span>
          <v-btn to="/register" variant="text" color="primary" size="small">
            Зарегистрироваться
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { extractApiError } from '@/api/client'
import { login } from '@/stores/auth'

const route = useRoute()
const router = useRouter()

const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

const justRegistered = computed(() => route.query.registered === '1')

async function submit() {
  if (!username.value.trim() || !password.value) {
    error.value = 'Введите логин и пароль.'
    return
  }
  loading.value = true
  error.value = ''
  try {
    await login(username.value.trim(), password.value)
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/autobases'
    router.push(redirect)
  } catch (err) {
    error.value = extractApiError(err, 'Неверный логин или пароль.')
  } finally {
    loading.value = false
  }
}
</script>
