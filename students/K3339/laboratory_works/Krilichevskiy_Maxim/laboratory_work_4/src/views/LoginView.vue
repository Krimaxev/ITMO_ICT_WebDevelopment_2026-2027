<template>
  <v-row justify="center" class="mt-8">
    <v-col cols="12" sm="8" md="4">
      <v-card class="pa-4">
        <v-card-title class="text-center">Вход — Учёт ГСМ</v-card-title>
        <v-card-text>
          <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
          <v-form @submit.prevent="submit">
            <v-text-field v-model="username" label="Логин" required />
            <v-text-field v-model="password" label="Пароль" type="password" required />
            <v-btn type="submit" color="primary" block class="mt-2">Войти</v-btn>
          </v-form>
        </v-card-text>
        <v-card-actions class="justify-center">
          <v-btn to="/register" variant="text" color="primary">Регистрация</v-btn>
        </v-card-actions>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import { api, errorText, loadMe, saveToken } from '@/api'

export default {
  name: 'LoginView',
  data() {
    return {
      username: '',
      password: '',
      error: '',
    }
  },
  methods: {
    async submit() {
      this.error = ''
      try {
        const response = await api.post('/auth/token/login/', {
          username: this.username,
          password: this.password,
        })
        saveToken(response.data.auth_token)
        await loadMe()
        this.$router.push('/autobases')
      } catch (err) {
        this.error = errorText(err, 'Неверный логин или пароль.')
      }
    },
  },
}
</script>
