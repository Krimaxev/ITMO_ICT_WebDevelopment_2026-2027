<template>
  <v-app>
    <!-- Боковое меню и верхняя панель показываются только авторизованному пользователю -->
    <v-navigation-drawer
      v-if="loggedIn"
      v-model="drawer"
      app
      class="no-print"
    >
      <v-list-item
        title="Учёт ГСМ"
        subtitle="Вариант 17 · ЛР4"
        prepend-icon="mdi-gas-station"
        class="py-3"
      />
      <v-divider />

      <v-list density="comfortable" nav>
        <v-list-subheader>Предприятие</v-list-subheader>
        <v-list-item
          to="/autobases"
          prepend-icon="mdi-garage-variant"
          title="Автобазы и гаражи"
        />
        <v-list-item
          to="/cars"
          prepend-icon="mdi-truck"
          title="Автомобили"
        />
        <v-list-item
          to="/staff"
          prepend-icon="mdi-account-group"
          title="Персонал"
        />
        <v-list-item
          to="/references"
          prepend-icon="mdi-book-open-variant"
          title="Справочники"
        />

        <v-divider class="my-2" />
        <v-list-subheader>Документы</v-list-subheader>
        <v-list-item
          to="/waybills"
          prepend-icon="mdi-file-document-outline"
          title="Путевые листы"
        />
        <v-list-item
          to="/sheets"
          prepend-icon="mdi-clipboard-list-outline"
          title="Раздаточные ведомости"
        />

        <v-divider class="my-2" />
        <v-list-subheader>Аналитика</v-list-subheader>
        <v-list-item
          to="/queries"
          prepend-icon="mdi-database-search"
          title="Запросы"
        />
        <v-list-item
          to="/report"
          prepend-icon="mdi-chart-box-outline"
          title="Отчёт"
        />

        <v-divider class="my-2" />
        <v-list-item
          to="/profile"
          prepend-icon="mdi-account-circle-outline"
          title="Профиль"
        />
      </v-list>
    </v-navigation-drawer>

    <v-app-bar v-if="loggedIn" color="primary" density="comfortable" class="no-print">
      <v-app-bar-nav-icon @click="drawer = !drawer" />
      <v-toolbar-title>{{ pageTitle }}</v-toolbar-title>
      <v-spacer />
      <v-btn
        v-if="authState.user"
        to="/profile"
        variant="text"
        prepend-icon="mdi-account"
      >
        {{ authState.user.username }}
      </v-btn>
      <v-btn
        variant="text"
        prepend-icon="mdi-logout"
        @click="handleLogout"
      >
        Выход
      </v-btn>
    </v-app-bar>

    <v-main class="bg-grey-lighten-4">
      <v-container fluid class="pa-4 pa-md-6">
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { authState, fetchCurrentUser, isAuthenticated, logout } from '@/stores/auth'

const drawer = ref(true)
const route = useRoute()
const router = useRouter()

const loggedIn = computed(() => isAuthenticated())
const pageTitle = computed(() => route.meta?.title || 'Учёт ГСМ')

onMounted(() => {
  if (authState.token && !authState.user) {
    fetchCurrentUser().catch(() => {
      router.push('/login')
    })
  }
})

async function handleLogout() {
  await logout()
  router.push('/login')
}
</script>

<style>
@media print {
  .no-print {
    display: none !important;
  }
  .v-main {
    padding: 0 !important;
    background: #fff !important;
  }
}
</style>
