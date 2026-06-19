import api from './api'

export const authService = {
  register(payload) {
    return api.post('/auth/register/', payload).then((r) => r.data)
  },
  login(payload) {
    return api.post('/auth/login/', payload).then((r) => r.data)
  },
  verifyMfa(payload) {
    return api.post('/auth/login/mfa-verify/', payload).then((r) => r.data)
  },
  logout(refresh) {
    return api.post('/auth/logout/', { refresh }).then((r) => r.data)
  },
  me() {
    return api.get('/auth/me/').then((r) => r.data)
  },
  updateMe(payload) {
    return api.patch('/auth/me/', payload).then((r) => r.data)
  },
  enableMfa(payload) {
    return api.post('/auth/mfa/enable/', payload).then((r) => r.data)
  },
  disableMfa() {
    return api.post('/auth/mfa/disable/').then((r) => r.data)
  },
  requestPasswordReset(email) {
    return api.post('/auth/password/reset/', { email }).then((r) => r.data)
  },
  confirmPasswordReset(payload) {
    return api.post('/auth/password/reset/confirm/', payload).then((r) => r.data)
  },
  createAnonymousSession() {
    return api.post('/auth/anonymous-session/').then((r) => r.data)
  },
  refreshToken(refresh) {
    return api.post('/auth/token/refresh/', { refresh }).then((r) => r.data)
  },
}
