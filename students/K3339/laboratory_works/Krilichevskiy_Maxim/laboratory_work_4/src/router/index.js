import { createRouter, createWebHistory } from 'vue-router'
import { auth } from '@/api'

import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import ProfileView from '@/views/ProfileView.vue'
import AutobasesView from '@/views/AutobasesView.vue'
import CarsView from '@/views/CarsView.vue'
import StaffView from '@/views/StaffView.vue'
import ReferencesView from '@/views/ReferencesView.vue'
import WaybillsView from '@/views/WaybillsView.vue'
import DistributionSheetsView from '@/views/DistributionSheetsView.vue'
import QueriesView from '@/views/QueriesView.vue'
import ReportView from '@/views/ReportView.vue'

const routes = [
  { path: '/', redirect: '/autobases' },
  { path: '/login', component: LoginView, meta: { guest: true, title: 'Вход' } },
  { path: '/register', component: RegisterView, meta: { guest: true, title: 'Регистрация' } },
  { path: '/profile', component: ProfileView, meta: { auth: true, title: 'Профиль' } },
  { path: '/autobases', component: AutobasesView, meta: { auth: true, title: 'Автобазы и гаражи' } },
  { path: '/cars', component: CarsView, meta: { auth: true, title: 'Автомобили' } },
  { path: '/staff', component: StaffView, meta: { auth: true, title: 'Персонал' } },
  { path: '/references', component: ReferencesView, meta: { auth: true, title: 'Справочники' } },
  { path: '/waybills', component: WaybillsView, meta: { auth: true, title: 'Путевые листы' } },
  { path: '/sheets', component: DistributionSheetsView, meta: { auth: true, title: 'Раздаточные ведомости' } },
  { path: '/queries', component: QueriesView, meta: { auth: true, title: 'Запросы' } },
  { path: '/report', component: ReportView, meta: { auth: true, title: 'Отчёт' } },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: routes,
})

// Не пускаем без токена на закрытые страницы, а вошедшего уводим с /login.
router.beforeEach(function (to) {
  if (to.meta.auth && !auth.token) return '/login'
  if (to.meta.guest && auth.token) return '/autobases'
})

export default router
