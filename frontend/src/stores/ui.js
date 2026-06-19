import { defineStore } from 'pinia'

let _id = 0

export const useUiStore = defineStore('ui', {
  state: () => ({
    toasts: [],
    sidebarOpen: false,
  }),
  actions: {
    toast({ title, message, variant = 'info', timeout = 4000 }) {
      const id = ++_id
      this.toasts.push({ id, title, message, variant })
      if (timeout > 0) {
        setTimeout(() => this.dismissToast(id), timeout)
      }
      return id
    },
    success(message, title) { return this.toast({ title, message, variant: 'success' }) },
    error(message, title)   { return this.toast({ title, message, variant: 'error' }) },
    warn(message, title)    { return this.toast({ title, message, variant: 'warning' }) },
    info(message, title)    { return this.toast({ title, message, variant: 'info' }) },
    dismissToast(id) {
      this.toasts = this.toasts.filter((t) => t.id !== id)
    },
    toggleSidebar() { this.sidebarOpen = !this.sidebarOpen },
    closeSidebar() { this.sidebarOpen = false },
  },
})
