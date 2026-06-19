import { defineStore } from 'pinia'
import { authService } from '@/services/authService'

const TOKEN_KEY = 'hy_tokens'
const USER_KEY = 'hy_user'

const loadTokens = () => {
  try {
    return JSON.parse(localStorage.getItem(TOKEN_KEY) || 'null')
  } catch { return null }
}

const saveTokens = (t) => {
  if (t) localStorage.setItem(TOKEN_KEY, JSON.stringify(t))
  else localStorage.removeItem(TOKEN_KEY)
}

const loadUser = () => {
  try { return JSON.parse(localStorage.getItem(USER_KEY) || 'null') } catch { return null }
}

const saveUser = (u) => {
  if (u) localStorage.setItem(USER_KEY, JSON.stringify(u))
  else localStorage.removeItem(USER_KEY)
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: loadUser(),
    accessToken: loadTokens()?.access || null,
    refreshToken: loadTokens()?.refresh || null,
    mfaPending: false,
    mfaEmail: null,
    isLoading: false,
    error: null,
  }),
  getters: {
    isAuthenticated: (s) => !!s.accessToken && !!s.user,
    isStaff: (s) => ['superadmin', 'content_manager', 'case_officer', 'field_officer', 'paralegal'].includes(s.user?.role),
    hasRole: (s) => (...roles) => roles.includes(s.user?.role),
  },
  actions: {
    async login(credentials) {
      this.isLoading = true; this.error = null
      try {
        const res = await authService.login(credentials)
        if (res.data?.mfa_required) {
          this.mfaPending = true
          this.mfaEmail = credentials.email
          return { mfaRequired: true }
        }
        this._setSession(res.data.user, res.data.tokens)
        return { ok: true }
      } catch (err) {
        this.error = err.response?.data?.message || 'Login failed'
        throw err
      } finally { this.isLoading = false }
    },
    async verifyMfa(code) {
      this.isLoading = true; this.error = null
      try {
        const res = await authService.verifyMfa({ email: this.mfaEmail, code })
        this.mfaPending = false
        this.mfaEmail = null
        this._setSession(res.data.user, res.data.tokens)
        return { ok: true }
      } catch (err) {
        this.error = err.response?.data?.message || 'Invalid code'
        throw err
      } finally { this.isLoading = false }
    },
    async register(payload) {
      this.isLoading = true; this.error = null
      try {
        const res = await authService.register(payload)
        this._setSession(res.data.user, res.data.tokens)
        return { ok: true }
      } catch (err) {
        this.error = err.response?.data?.message || 'Registration failed'
        throw err
      } finally { this.isLoading = false }
    },
    async fetchCurrentUser() {
      try {
        const res = await authService.me()
        this.user = res.data
        saveUser(res.data)
        return res.data
      } catch (err) { return null }
    },
    async updateProfile(payload) {
      const res = await authService.updateMe(payload)
      this.user = res.data
      saveUser(this.user)
      return res.data
    },
    async logout() {
      try { if (this.refreshToken) await authService.logout(this.refreshToken) } catch {}
      this._clearSession()
    },
    async refreshAccessToken() {
      if (!this.refreshToken) { this._clearSession(); return false }
      try {
        const res = await authService.refreshToken(this.refreshToken)
        this.accessToken = res.access
        // Optional: rotating refresh
        if (res.refresh) this.refreshToken = res.refresh
        saveTokens({ access: this.accessToken, refresh: this.refreshToken })
        return true
      } catch (err) {
        this._clearSession()
        return false
      }
    },
    _setSession(user, tokens) {
      this.user = user
      this.accessToken = tokens.access
      this.refreshToken = tokens.refresh
      saveUser(user)
      saveTokens(tokens)
    },
    _clearSession() {
      this.user = null
      this.accessToken = null
      this.refreshToken = null
      saveUser(null)
      saveTokens(null)
    },
  },
})
