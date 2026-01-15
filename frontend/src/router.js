import { createRouter, createWebHistory } from 'vue-router'
import store from './store'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('./views/Home.vue')
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('./views/Login.vue')
  },
  {
    path: '/auth/callback',
    name: 'AuthCallback',
    component: () => import('./views/AuthCallback.vue')
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('./views/Dashboard.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/software',
    name: 'SoftwareCatalog',
    component: () => import('./views/SoftwareCatalog.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/configurations',
    name: 'ConfigurationList',
    component: () => import('./views/ConfigurationList.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/configurations/:id/edit',
    name: 'ConfigurationEditor',
    component: () => import('./views/ConfigurationEditor.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/installations',
    name: 'InstallationMonitor',
    component: () => import('./views/InstallationMonitor.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('./views/Profile.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard for authentication
router.beforeEach((to, from, next) => {
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const isAuthenticated = store.getters['auth/isAuthenticated']

  if (requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (to.path === '/login' && isAuthenticated) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
