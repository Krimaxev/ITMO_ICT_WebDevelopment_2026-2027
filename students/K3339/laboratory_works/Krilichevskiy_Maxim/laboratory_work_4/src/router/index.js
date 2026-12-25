import { createRouter, createWebHistory } from 'vue-router'
import { isAuthenticated } from '@/stores/auth'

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
  {
    path: '/',
    redirect: () => (isAuthenticated() ? '/autobases' : '/login'),
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { guestOnly: true, title: 'Вход' },
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView,
    meta: { guestOnly: true, title: 'Регистрация' },
  },
  {
    path: '/profile',
    name: 'profile',
    component: ProfileView,
    meta: { requiresAuth: true, title: 'Профиль сотрудника' },
  },
  {
    path: '/autobases',
    name: 'autobases',
    component: AutobasesView,
    meta: { requiresAuth: true, title: 'Автобазы и гаражи' },
  },
  {
    path: '/cars',
    name: 'cars',
    component: CarsView,
    meta: { requiresAuth: true, title: 'Автомобили' },
  },
  {
    path: '/staff',
    name: 'staff',
    component: StaffView,
    meta: { requiresAuth: true, title: 'Персонал' },
  },
  {
    path: '/references',
    name: 'references',
    component: ReferencesView,
    meta: { requiresAuth: true, title: 'Справочники' },
  },
  {
    path: '/waybills',
    name: 'waybills',
    component: WaybillsView,
    meta: { requiresAuth: true, title: 'Путевые листы' },
  },
  {
    path: '/sheets',
    name: 'sheets',
    component: DistributionSheetsView,
    meta: { requiresAuth: true, title: 'Раздаточные ведомости' },
  },
  {
    path: '/queries',
    name: 'queries',
    component: QueriesView,
    meta: { requiresAuth: true, title: 'Аналитические запросы' },
  },
  {
    path: '/report',
    name: 'report',
    component: ReportView,
    meta: { requiresAuth: true, title: 'Отчёт по ГСМ' },
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

// Навигационный guard: защищает приватные страницы от неавторизованных пользователей.
router.beforeEach((to) => {
  const authed = isAuthenticated()
  if (to.meta.requiresAuth && !authed) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.guestOnly && authed) {
    return { name: 'autobases' }
  }
})

export default router
