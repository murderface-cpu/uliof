import { defineStore } from 'pinia'
import { resourceService, eventService, referralService, cmsService, analyticsService, reportService } from '@/services/resourceService'

export const useResourcesStore = defineStore('resources', {
  state: () => ({
    resources: [],
    categories: [],
    pagination: { count: 0, page: 1, page_size: 20, total_pages: 1 },
    filters: { search: '', category: '', language: '' },
    isLoading: false,
  }),
  actions: {
    async fetchResources(params = {}) {
      this.isLoading = true
      try {
        const res = await resourceService.list({ ...this.filters, ...params })
        this.resources = res.data
        this.pagination = res.meta || this.pagination
        return res
      } finally { this.isLoading = false }
    },
    async fetchCategories() {
      const res = await resourceService.categories()
      this.categories = res.data || []
      return this.categories
    },
    async fetchFeatured() {
      const res = await resourceService.featured()
      return res.data || []
    },
  },
})

export const useEventsStore = defineStore('events', {
  state: () => ({
    events: [],
    upcoming: [],
    isLoading: false,
  }),
  actions: {
    async fetchUpcoming() {
      this.isLoading = true
      try {
        const res = await eventService.upcoming()
        this.upcoming = res.data || []
        return this.upcoming
      } finally { this.isLoading = false }
    },
    async fetchAll(params = {}) {
      this.isLoading = true
      try {
        const res = await eventService.list(params)
        this.events = res.data || []
        return this.events
      } finally { this.isLoading = false }
    },
  },
})

export const useReferralStore = defineStore('referrals', {
  state: () => ({
    organisations: [],
    map: { features: [] },
    isLoading: false,
  }),
  actions: {
    async fetchOrganisations(params = {}) {
      this.isLoading = true
      try {
        const res = await referralService.organisations(params)
        this.organisations = res.data || []
        return this.organisations
      } finally { this.isLoading = false }
    },
    async fetchMap(params = {}) {
      this.isLoading = true
      try {
        const res = await referralService.map(params)
        this.map = res.data || { features: [] }
        return this.map
      } finally { this.isLoading = false }
    },
  },
})

export const useCmsStore = defineStore('cms', {
  state: () => ({
    hero: null,
    announcements: [],
  }),
  actions: {
    async fetchActiveHero() {
      try {
        const res = await cmsService.activeHero()
        this.hero = res.data
        return this.hero
      } catch { return null }
    },
    async fetchAnnouncements() {
      try {
        const res = await cmsService.announcements()
        this.announcements = res.data || []
        return this.announcements
      } catch { return [] }
    },
  },
})

export const useAnalyticsStore = defineStore('analytics', {
  state: () => ({
    kpi: null,
    impactSummary: null,
  }),
  actions: {
    async fetchKpi() {
      try {
        const res = await analyticsService.kpi()
        this.kpi = res.data
        return this.kpi
      } catch { return null }
    },
    async fetchImpactSummary() {
      try {
        const res = await reportService.impactSummary()
        this.impactSummary = res.data
        return this.impactSummary
      } catch { return null }
    },
  },
})
