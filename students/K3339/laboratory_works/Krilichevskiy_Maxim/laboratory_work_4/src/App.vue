<template>
  <v-app>
    <v-navigation-drawer v-if="auth.token" v-model="drawer" app class="no-print">
      <v-list nav>
        <v-list-item title="Учёт ГСМ" prepend-icon="mdi-gas-station" />
        <v-divider class="my-2" />
        <v-list-item to="/autobases" title="Автобазы и гаражи" prepend-icon="mdi-garage-variant" />
        <v-list-item to="/cars" title="Автомобили" prepend-icon="mdi-truck" />
        <v-list-item to="/staff" title="Персонал" prepend-icon="mdi-account-group" />
        <v-list-item to="/references" title="Справочники" prepend-icon="mdi-book-open-variant" />
        <v-list-item to="/waybills" title="Путевые листы" prepend-icon="mdi-file-document-outline" />
        <v-list-item to="/sheets" title="Раздаточные ведомости" prepend-icon="mdi-clipboard-list-outline" />
        <v-list-item to="/queries" title="Запросы" prepend-icon="mdi-database-search" />
        <v-list-item to="/report" title="Отчёт" prepend-icon="mdi-chart-box-outline" />
        <v-divider class="my-2" />
        <v-list-item to="/profile" title="Профиль" prepend-icon="mdi-account-circle-outline" />
      </v-list>
    </v-navigation-drawer>

    <v-app-bar v-if="auth.token" color="primary" class="no-print">
      <v-app-bar-nav-icon @click="drawer = !drawer" />
      <v-toolbar-title>{{ $route.meta.title || 'Учёт ГСМ' }}</v-toolbar-title>
      <v-spacer />
      <v-btn v-if="auth.user" to="/profile" variant="text">{{ auth.user.username }}</v-btn>
      <v-btn variant="text" @click="logout">Выход</v-btn>
    </v-app-bar>

    <v-main class="bg-grey-lighten-4">
      <v-container fluid class="pa-4">
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
import { api, auth, loadMe, saveToken } from '@/api'

export default {
  name: 'App',
  data() {
    return {
      drawer: true,
      auth: auth,
    }
  },
  mounted() {
    if (auth.token && !auth.user) {
      loadMe().catch(() => this.$router.push('/login'))
    }
  },
  methods: {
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

<style>
@media print {
  .no-print { display: none !important; }
  .v-main { padding: 0 !important; background: #fff !important; }
}
</style>
