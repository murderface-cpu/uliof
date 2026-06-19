import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  // Public
  { path: '/',                    name: 'home',               component: () => import('@/views/public/HomeView.vue') },
  { path: '/about',               name: 'about',              component: () => import('@/views/public/AboutView.vue') },
  { path: '/resources',           name: 'resources',          component: () => import('@/views/public/ResourcesView.vue') },
  { path: '/resources/:slug',     name: 'resource-detail',    component: () => import('@/views/public/ResourceDetailView.vue'), props: true },
  { path: '/events',              name: 'events',             component: () => import('@/views/public/EventsView.vue') },
  { path: '/get-help',            name: 'get-help',           component: () => import('@/views/public/GetHelpView.vue') },
  { path: '/referral-map',        name: 'referral-map',       component: () => import('@/views/public/ReferralMapView.vue') },
  { path: '/emergency',           name: 'emergency',          component: () => import('@/views/public/EmergencyView.vue'), meta: { noindex: true } },
  { path: '/contact',             name: 'contact',            component: () => import('@/views/public/ContactView.vue') },
  { path: '/pages/:slug',         name: 'page',               component: () => import('@/views/public/PageView.vue'), props: true },

  // Auth
  { path: '/login',               name: 'login',              component: () => import('@/views/auth/LoginView.vue'),       meta: { guestOnly: true } },
  { path: '/register',            name: 'register',           component: () => import('@/views/auth/RegisterView.vue'),    meta: { guestOnly: true } },
  { path: '/mfa',                 name: 'mfa',                component: () => import('@/views/auth/MfaVerifyView.vue') },
  { path: '/password-reset',      name: 'password-reset',     component: () => import('@/views/auth/PasswordResetView.vue') },

  // Intake
  { path: '/get-help/intake',         name: 'intake',           component: () => import('@/views/intake/CaseIntakeView.vue'),      meta: { requiresAuth: true } },
  { path: '/get-help/report-safely',  name: 'anonymous-intake', component: () => import('@/views/intake/AnonymousIntakeView.vue') },
  { path: '/get-help/track',          name: 'track-case',       component: () => import('@/views/intake/TrackCaseView.vue') },

  // Dashboard
  { path: '/dashboard',                  name: 'dashboard',        component: () => import('@/views/dashboard/DashboardView.vue'),    meta: { requiresAuth: true } },
  { path: '/dashboard/cases',            name: 'dashboard.cases',  component: () => import('@/views/dashboard/MyCasesView.vue'),     meta: { requiresAuth: true } },
  { path: '/dashboard/cases/:id',        name: 'case-detail',      component: () => import('@/views/dashboard/CaseDetailView.vue'),  meta: { requiresAuth: true }, props: true },
  { path: '/dashboard/impact',           name: 'dashboard.impact', component: () => import('@/views/dashboard/ImpactView.vue'),       meta: { requiresAuth: true, roles: ['superadmin','case_officer','donor','paralegal'] } },
  { path: '/dashboard/field-report',     name: 'dashboard.field',  component: () => import('@/views/dashboard/FieldReportView.vue'),  meta: { requiresAuth: true, roles: ['superadmin','field_officer','case_officer'] } },

  // Admin
  { path: '/admin-panel',                name: 'admin',            component: () => import('@/views/admin/AdminView.vue'),           meta: { requiresAuth: true, roles: ['superadmin','content_manager'] } },
  { path: '/admin-panel/users',          name: 'admin.users',      component: () => import('@/views/admin/UsersView.vue'),           meta: { requiresAuth: true, roles: ['superadmin'] } },
  { path: '/admin-panel/content',        name: 'admin.content',    component: () => import('@/views/admin/ContentView.vue'),         meta: { requiresAuth: true, roles: ['superadmin','content_manager'] } },
  { path: '/admin-panel/events',         name: 'admin.events',     component: () => import('@/views/admin/EventsAdminView.vue'),     meta: { requiresAuth: true, roles: ['superadmin','content_manager'] } },

  // 404
  { path: '/:pathMatch(.*)*',            name: 'not-found',        component: () => import('@/views/public/NotFoundView.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, saved) {
    if (saved) return saved
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  // If route requires auth and user is not authenticated, send to login
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { next: to.fullPath } }
  }
  // Guest-only routes
  if (to.meta.guestOnly && auth.isAuthenticated) {
    return { name: 'dashboard' }
  }
  // Role-gated routes
  if (to.meta.roles && auth.user) {
    if (!to.meta.roles.includes(auth.user.role)) {
      return { name: 'dashboard' }
    }
  }
  return true
})

export default router
