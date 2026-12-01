import { defineStore } from 'pinia'
import { api } from '@/api'
import { clearTokens, setTokens } from '@/api/http'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    loaded: false,
  }),
  getters: {
    isLogin: (s) => !!s.user,
    isAdmin: (s) => s.user?.role === 'admin',
    isStudent: (s) => !!s.user && s.user.role !== 'admin',
  },
  actions: {
    async login(email, password) {
      const data = await api.login({ email, password })
      setTokens(data.access_token, data.refresh_token)
      this.user = data.user
      this.loaded = true
      return data.user
    },
    async register(payload) {
      return api.register(payload)
    },
    async fetchMe() {
      if (!localStorage.getItem('cw_access')) {
        this.loaded = true
        return null
      }
      try {
        this.user = await api.me()
      } catch (e) {
        this.user = null
      }
      this.loaded = true
      return this.user
    },
    async logout() {
      const refresh = localStorage.getItem('cw_refresh')
      try { await api.logout(refresh) } catch (e) { /* ignore */ }
      clearTokens()
      this.user = null
    },
  },
})
