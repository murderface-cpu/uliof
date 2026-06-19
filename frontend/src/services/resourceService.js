import api from './api'

export const resourceService = {
  list(params = {}) {
    return api.get('/resources/', { params }).then((r) => r.data)
  },
  get(slug) {
    return api.get(`/resources/${slug}/`).then((r) => r.data)
  },
  featured() {
    return api.get('/resources/featured/').then((r) => r.data)
  },
  categories() {
    return api.get('/resources-categories/').then((r) => r.data)
  },
  incrementView(slug) {
    return api.post(`/resources/${slug}/view/`).then((r) => r.data)
  },
}

export const eventService = {
  list(params = {}) {
    return api.get('/events/', { params }).then((r) => r.data)
  },
  get(id) {
    return api.get(`/events/${id}/`).then((r) => r.data)
  },
  upcoming() {
    return api.get('/events/upcoming/').then((r) => r.data)
  },
  register(id, payload) {
    return api.post(`/events/${id}/register/`, payload).then((r) => r.data)
  },
}

export const reportService = {
  fieldReports(params = {}) {
    return api.get('/reports/field/', { params }).then((r) => r.data)
  },
  createFieldReport(payload) {
    return api.post('/reports/field/', payload).then((r) => r.data)
  },
  impactSummary() {
    return api.get('/reports/impact/summary/').then((r) => r.data)
  },
  impactBySettlement() {
    return api.get('/reports/impact/by-settlement/').then((r) => r.data)
  },
  donorReports(params = {}) {
    return api.get('/reports/donor/', { params }).then((r) => r.data)
  },
  generateDonorReport(payload) {
    return api.post('/reports/donor/generate/', payload).then((r) => r.data)
  },
}

export const referralService = {
  organisations(params = {}) {
    return api.get('/referrals/organisations/', { params }).then((r) => r.data)
  },
  services(params = {}) {
    return api.get('/referrals/services/', { params }).then((r) => r.data)
  },
  map(params = {}) {
    return api.get('/referrals/organisations/map/', { params }).then((r) => r.data)
  },
  request(payload) {
    return api.post('/referrals/request/', payload).then((r) => r.data)
  },
  myRequests(params = {}) {
    return api.get('/referrals/request/', { params }).then((r) => r.data)
  },
}

export const cmsService = {
  activeHero() {
    return api.get('/cms/hero/active/').then((r) => r.data)
  },
  pages(params = {}) {
    return api.get('/cms/pages/', { params }).then((r) => r.data)
  },
  getPage(slug) {
    return api.get(`/cms/pages/${slug}/`).then((r) => r.data)
  },
  announcements() {
    return api.get('/cms/announcements/').then((r) => r.data)
  },
}

export const analyticsService = {
  kpi() {
    return api.get('/analytics/kpi/').then((r) => r.data)
  },
  track(payload) {
    return api.post('/analytics/track/', payload).then((r) => r.data)
  },
}

export const notificationService = {
  list() {
    return api.get('/notifications/').then((r) => r.data)
  },
  markRead(id) {
    return api.post(`/notifications/${id}/read/`).then((r) => r.data)
  },
  markAllRead() {
    return api.post('/notifications/read-all/').then((r) => r.data)
  },
}
