import { createRouter, createWebHistory } from 'vue-router'
import { routes } from './routes'
import { decodeJwtPayload, useAuthStore } from '../stores/auth'
import { TOKEN_STORAGE_KEY } from '../constants/api'
import { USER_ROLES } from '../constants/roles'

export const router = createRouter({
  history: createWebHistory(),
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.path === from.path) return false
    return { top: 0 }
  },
  routes: [
    {
      path: routes.HOME,
      name: 'Sources',
      component: () => import('../pages/SourcesPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: routes.SOURCE_PASSWORDS,
      name: 'SourcePasswords',
      component: () => import('../pages/SourcePasswordsPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: routes.CLIENTS,
      name: 'Clients',
      component: () => import('../pages/ClientsPage.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: routes.USERS,
      name: 'Users',
      component: () => import('../pages/UsersPage.vue'),
      meta: { requiresAuth: true, requiresAdmin: true },
    },
    {
      path: routes.USER_DETAIL,
      name: 'UserDetail',
      component: () => import('../pages/UserDetailPage.vue'),
      meta: { requiresAuth: true, requiresAdmin: true },
    },
    {
      path: routes.LOGIN,
      name: 'Login',
      component: () => import('../pages/LoginPage.vue'),
    },
    {
      path: routes.REGISTER,
      name: 'Register',
      component: () => import('../pages/RegisterPage.vue'),
    },
  ],
})

router.beforeEach((to) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY)
  if (to.meta.requiresAuth && !token) {
    return { path: routes.LOGIN, query: { redirect: to.fullPath } }
  }
  if (to.meta.requiresAdmin) {
    if (!token) {
      return { path: routes.LOGIN, query: { redirect: to.fullPath } }
    }
    const authStore = useAuthStore()
    const role = authStore.user?.role ?? decodeJwtPayload(token)?.role
    if (role !== USER_ROLES.ADMIN) return routes.HOME
  }
  return true
})
