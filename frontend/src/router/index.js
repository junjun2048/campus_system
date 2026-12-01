import { createRouter, createWebHashHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  { path: '/', redirect: '/home' },
  { path: '/login', component: () => import('@/views/Login.vue'), meta: { public: true } },
  { path: '/forgot-password', component: () => import('@/views/ForgotPassword.vue'), meta: { public: true } },
  { path: '/register', component: () => import('@/views/Register.vue'), meta: { public: true } },
  { path: '/home', component: () => import('@/views/Home.vue') },
  { path: '/post/:id', component: () => import('@/views/PostDetail.vue') },
  { path: '/create', component: () => import('@/views/PostCreate.vue'), meta: { auth: true, student: true } },
  { path: '/profile', component: () => import('@/views/Profile.vue'), meta: { auth: true } },
  { path: '/messages', component: () => import('@/views/Messages.vue'), meta: { auth: true } },
  { path: '/match', component: () => import('@/views/Match.vue'), meta: { auth: true, student: true } },
  { path: '/deals', component: () => import('@/views/Deals.vue'), meta: { auth: true, student: true } },
  { path: '/notifications', component: () => import('@/views/Notifications.vue'), meta: { auth: true } },
  { path: '/advisors', redirect: { path: '/home', query: { section: 'advisor' } } },
  { path: '/advisors/:id', redirect: (to) => ({ path: `/post/${to.params.id}` }) },
  { path: '/legal', component: () => import('@/views/Legal.vue'), meta: { public: true } },
  { path: '/admin', component: () => import('@/views/Admin.vue'), meta: { auth: true, admin: true } },
]

const router = createRouter({ history: createWebHashHistory(), routes })

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!auth.loaded) await auth.fetchMe()
  if (to.meta.auth && !auth.isLogin) return { path: '/login', query: { redirect: to.fullPath } }
  if (to.meta.admin && !auth.isAdmin) return { path: '/home' }
  if (to.meta.student && auth.isAdmin) return { path: '/admin' }   // 管理员不需要学生功能
  return true
})

export default router
