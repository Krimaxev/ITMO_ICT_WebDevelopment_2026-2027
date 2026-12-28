<template>
  <v-row justify="center" class="mt-8">
    <v-col cols="12" sm="8" md="4">
      <v-card class="pa-4">
        <v-card-title class="text-center">Регистрация сотрудника</v-card-title>
        <v-card-text>
          <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
          <v-form @submit.prevent="submit">
            <v-text-field v-model="username" label="Логин" required />
            <v-text-field v-model="email" label="Email (необязательно)" type="email" />
            <v-text-field v-model="password" label="Пароль" type="password" required />
            <v-text-field v-model="password2" label="Повторите пароль" type="password" required />
            <v-btn type="submit" color="primary" block class="mt-2">Зарегистрироваться</v-btn>
          </v-form>
        </v-card-text>
        <v-card-actions class="justify-center">
          <v-btn to="/login" variant="text" color="primary">Уже есть аккаунт? Войти</v-btn>
        </v-card-actions>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import { api, errorText } from '@/api'

export default {
  name: 'RegisterView',
  data() {
    return {
      username: '',
      email: '',
      password: '',
      password2: '',
      error: '',
    }
  },
  methods: {
    async submit() {
      this.error = ''
      if (this.password !== this.password2) {
        this.error = 'Пароли не совпадают.'
        return
      }
      try {
        await api.post('/auth/users/', {
          username: this.username,
          email: this.email,
          password: this.password,
        })
        this.$router.push('/login')
      } catch (err) {
        this.error = errorText(err, 'Не удалось зарегистрироваться.')
      }
    },
  },
}
</script>
