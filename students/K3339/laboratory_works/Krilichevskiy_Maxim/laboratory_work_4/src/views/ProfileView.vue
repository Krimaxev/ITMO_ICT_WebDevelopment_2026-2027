<template>
  <v-row>
    <v-col cols="12" md="6">
      <v-card class="pa-4">
        <v-card-title>Профиль</v-card-title>
        <v-card-text>
          <v-alert v-if="message" type="success" class="mb-3">{{ message }}</v-alert>
          <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>
          <v-form @submit.prevent="saveProfile">
            <v-text-field :model-value="username" label="Логин" disabled />
            <v-text-field v-model="lastName" label="Фамилия" />
            <v-text-field v-model="firstName" label="Имя" />
            <v-text-field v-model="email" label="Email" type="email" />
            <v-btn type="submit" color="primary" class="mr-2">Сохранить</v-btn>
            <v-btn color="error" variant="outlined" @click="logout">Выйти</v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>

    <v-col cols="12" md="6">
      <v-card class="pa-4">
        <v-card-title>Смена пароля</v-card-title>
        <v-card-text>
          <v-form @submit.prevent="changePassword">
            <v-text-field v-model="oldPassword" label="Текущий пароль" type="password" required />
            <v-text-field v-model="newPassword" label="Новый пароль" type="password" required />
            <v-btn type="submit" color="primary">Сменить пароль</v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import { api, auth, errorText, loadMe, saveToken } from '@/api'

export default {
  name: 'ProfileView',
  data() {
    return {
      username: '',
      firstName: '',
      lastName: '',
      email: '',
      oldPassword: '',
      newPassword: '',
      message: '',
      error: '',
    }
  },
  async mounted() {
    try {
      const user = await loadMe()
      if (user) {
        this.username = user.username
        this.firstName = user.first_name || ''
        this.lastName = user.last_name || ''
        this.email = user.email || ''
      }
    } catch (err) {
      this.error = errorText(err)
    }
  },
  methods: {
    async saveProfile() {
      this.error = ''
      this.message = ''
      try {
        const response = await api.patch('/auth/users/me/', {
          first_name: this.firstName,
          last_name: this.lastName,
          email: this.email,
        })
        auth.user = response.data
        this.message = 'Профиль обновлён.'
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async changePassword() {
      this.error = ''
      this.message = ''
      try {
        await api.post('/auth/users/set_password/', {
          current_password: this.oldPassword,
          new_password: this.newPassword,
        })
        this.oldPassword = ''
        this.newPassword = ''
        this.message = 'Пароль изменён.'
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async logout() {
      try {
        await api.post('/auth/token/logout/')
      } catch (e) {}
      saveToken('')
      this.$router.push('/login')
    },
  },
}
</script>
