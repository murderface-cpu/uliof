import { defineStore } from 'pinia'
import { caseService } from '@/services/caseService'

export const useCasesStore = defineStore('cases', {
  state: () => ({
    cases: [],
    currentCase: null,
    pagination: { count: 0, page: 1, page_size: 20, total_pages: 1, next: null, previous: null },
    filters: { status: '', type: '', zone: '', search: '' },
    isLoading: false,
    submitting: false,
    error: null,
  }),
  actions: {
    async fetchCases(params = {}) {
      this.isLoading = true; this.error = null
      try {
        const res = await caseService.list({ ...this.filters, ...params })
        this.cases = res.data
        this.pagination = res.meta || this.pagination
        return res
      } catch (err) {
        this.error = err.response?.data?.message || 'Failed to load cases'
        throw err
      } finally { this.isLoading = false }
    },
    async fetchCaseById(id) {
      this.isLoading = true
      try {
        const res = await caseService.get(id)
        this.currentCase = res.data
        return res.data
      } finally { this.isLoading = false }
    },
    async createCase(payload) {
      this.submitting = true
      try {
        const res = await caseService.create(payload)
        return res.data
      } finally { this.submitting = false }
    },
    async updateCase(id, payload) {
      const res = await caseService.update(id, payload)
      if (this.currentCase?.id === id) this.currentCase = res.data
      return res.data
    },
    async addUpdate(caseId, note, updateType = 'note') {
      const res = await caseService.addUpdate(caseId, { note, update_type: updateType })
      return res.data
    },
    async uploadDocument(caseId, file, documentType = 'evidence') {
      const fd = new FormData()
      fd.append('file', file)
      fd.append('document_type', documentType)
      return caseService.uploadDocument(caseId, fd)
    },
    setFilters(filters) {
      this.filters = { ...this.filters, ...filters }
    },
    async createAnonymousCase(payload) {
      this.submitting = true
      try {
        const res = await caseService.submitAnonymous(payload)
        return res.data
      } finally { this.submitting = false }
    },
    async trackAnonymous(token) {
      this.isLoading = true
      try {
        const res = await caseService.trackAnonymous(token)
        return res.data
      } finally { this.isLoading = false }
    },
  },
})
