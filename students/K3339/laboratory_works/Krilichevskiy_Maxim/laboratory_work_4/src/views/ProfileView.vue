<template>
  <v-row>
    <!-- Карточка личных данных -->
    <v-col cols="12" md="6">
      <v-card elevation="2">
        <v-card-title class="d-flex align-center">
          <v-icon color="primary" class="mr-2">mdi-account-edit</v-icon>
          Данные учётной записи
        </v-card-title>
        <v-card-text>
          <v-alert v-if="profileSuccess" type="success" variant="tonal" class="mb-4" closable>
            {{ profileSuccess }}
          </v-alert>
          <v-alert v-if="profileError" type="error" variant="tonal" class="mb-4">
            {{ profileError }}
          </v-alert>

          <v-form @submit.prevent="saveProfile">
            <v-text-field
              :model-value="authState.user?.username || ''"
              label="Логин"
              variant="outlined"
              readonly
              disabled
              class="mb-2"
            />
            <v-text-field
              v-model="form.last_name"
              label="Фамилия"
              variant="outlined"
              class="mb-2"
            />
            <v-text-field
              v-model="form.first_name"
              label="Имя"
              variant="outlined"
              class="mb-2"
            />
            <v-text-field
              v-model="form.email"
              label="Email"
              type="email"
              variant="outlined"
              class="mb-4"
            />

            <v-alert
              v-if="authState.user?.employee_id"
              type="info"
              variant="tonal"
              class="mb-4"
            >
              Привязан к сотруднику гаража:
              <strong>{{ authState.user.garage_name }}</strong>
              ({{ authState.user.employee_position }})
            </v-alert>

            <div class="d-flex ga-3">
              <v-btn type="submit" color="primary" :loading="savingProfile">
                Сохранить изменения
              </v-btn>
              <v-btn color="error" variant="outlined" prepend-icon="mdi-logout" @click="doLogout">
                Выйти
              </v-btn>
            </div>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>

    <!-- Карточка смены пароля -->
    <v-col cols="12" md="6">
      <v-card elevation="2">
        <v-card-title class="d-flex align-center">
          <v-icon color="primary" class="mr-2">mdi-lock-reset</v-icon>
          Смена пароля
        </v-card-title>
        <v-card-text>
          <v-alert v-if="pwdSuccess" type="success" variant="tonal" class="mb-4" closable>
            {{ pwdSuccess }}
          </v-alert>
          <v-alert v-if="pwdError" type="error" variant="tonal" class="mb-4">
            {{ pwdError }}
          </v-alert>

          <v-form @submit.prevent="submitPassword">
            <v-text-field
              v-model="pwdForm.current"
              label="Текущий пароль"
              type="password"
              variant="outlined"
              required
              class="mb-2"
            />
            <v-text-field
              v-model="pwdForm.next"
              label="Новый пароль"
              type="password"
              variant="outlined"
              required
              class="mb-2"
            />
            <v-text-field
              v-model="pwdForm.confirm"
              label="Повторите новый пароль"
              type="password"
              variant="outlined"
              required
              class="mb-4"
            />
            <v-btn type="submit" color="primary" :loading="savingPwd">
              Сменить пароль
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { extractApiError } from '@/api/client'
import { authState, changePassword, fetchCurrentUser, logout, updateProfile } from '@/stores/auth'

const router = useRouter()

const form = reactive({
  first_name: '',
  last_name: '',
  email: '',
})
const savingProfile = ref(false)
const profileError = ref('')
const profileSuccess = ref('')

const pwdForm = reactive({
  current: '',
  next: '',
  confirm: '',
})
const savingPwd = ref(false)
const pwdError = ref('')
const pwdSuccess = ref('')

function syncFormFromUser(user) {
  if (!user) return
  form.first_name = user.first_name || ''
  form.last_name = user.last_name || ''
  form.email = user.email || ''
}

onMounted(async () => {
  try {
    const user = await fetchCurrentUser()
    syncFormFromUser(user)
  } catch (err) {
    profileError.value = extractApiError(err, 'Не удалось загрузить профиль.')
  }
})

async function saveProfile() {
  savingProfile.value = true
  profileError.value = ''
  profileSuccess.value = ''
  try {
    const updated = await updateProfile({
      first_name: form.first_name,
      last_name: form.last_name,
      email: form.email,
    })
    syncFormFromUser(updated)
    profileSuccess.value = 'Данные профиля сохранены.'
  } catch (err) {
    profileError.value = extractApiError(err, 'Не удалось обновить профиль.')
  } finally {
    savingProfile.value = false
  }
}

async function submitPassword() {
  pwdError.value = ''
  pwdSuccess.value = ''
  if (pwdForm.next !== pwdForm.confirm) {
    pwdError.value = 'Новый пароль и подтверждение не совпадают.'
    return
  }
  savingPwd.value = true
  try {
    await changePassword(pwdForm.current, pwdForm.next)
    pwdForm.current = ''
    pwdForm.next = ''
    pwdForm.confirm = ''
    pwdSuccess.value = 'Пароль успешно изменён.'
  } catch (err) {
    pwdError.value = extractApiError(err, 'Не удалось сменить пароль.')
  } finally {
    savingPwd.value = false
  }
}

async function doLogout() {
  await logout()
  router.push('/login')
}
</script>
