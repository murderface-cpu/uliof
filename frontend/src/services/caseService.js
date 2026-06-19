import api from './api'

export const caseService = {
  list(params = {}) {
    return api.get('/cases/', { params }).then((r) => r.data)
  },
  get(id) {
    return api.get(`/cases/${id}/`).then((r) => r.data)
  },
  create(payload) {
    return api.post('/cases/', payload).then((r) => r.data)
  },
  update(id, payload) {
    return api.patch(`/cases/${id}/`, payload).then((r) => r.data)
  },
  my() {
    return api.get('/cases/my/').then((r) => r.data)
  },
  addUpdate(caseId, payload) {
    return api.post(`/cases/${caseId}/updates/`, payload).then((r) => r.data)
  },
  getUpdates(caseId) {
    return api.get(`/cases/${caseId}/updates/`).then((r) => r.data)
  },
  uploadDocument(caseId, formData) {
    return api
      .post(`/cases/${caseId}/documents/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then((r) => r.data)
  },
  deleteDocument(caseId, docId) {
    return api.delete(`/cases/${caseId}/documents/${docId}/`).then((r) => r.data)
  },
  getSafety(caseId) {
    return api.get(`/cases/${caseId}/safety/`).then((r) => r.data)
  },
  updateSafety(caseId, payload) {
    return api.patch(`/cases/${caseId}/safety/`, payload).then((r) => r.data)
  },
  refer(caseId, payload) {
    return api.post(`/cases/${caseId}/referral/`, payload).then((r) => r.data)
  },
  escalate(caseId, note) {
    return api.post(`/cases/${caseId}/escalate/`, { note }).then((r) => r.data)
  },
  close(caseId, note) {
    return api.post(`/cases/${caseId}/close/`, { note }).then((r) => r.data)
  },
  reopen(caseId) {
    return api.post(`/cases/${caseId}/reopen/`).then((r) => r.data)
  },
  submitAnonymous(payload) {
    return api.post('/cases/anonymous/', payload).then((r) => r.data)
  },
  trackAnonymous(token) {
    return api.get(`/cases/anonymous/${token}/`).then((r) => r.data)
  },
  caseTypes() {
    return api.get('/cases/types/').then((r) => r.data)
  },
}
