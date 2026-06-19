<script setup>
// Section 7.1 signature element: the Quick Exit button.
// On click, clears local/session storage, replaces browser history, and
// redirects to a neutral site. Always rendered in App.vue.
import { LogOut } from 'lucide-vue-next'

const onClick = () => {
  try {
    // Clear all client storage
    localStorage.clear()
    sessionStorage.clear()
    // Replace history so Back button doesn't return here
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, '', 'about:blank')
      window.history.pushState(null, '', 'about:blank')
    }
  } catch {}
  // Hard navigate
  window.location.replace('https://www.google.com')
}
</script>

<template>
  <button
    @click="onClick"
    class="fixed top-3 right-3 z-40 inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-full bg-basalt-100 text-basalt-700 hover:bg-basalt-200 border border-basalt-50 shadow-card"
    aria-label="Leave this website quickly"
  >
    <LogOut class="w-3.5 h-3.5" />
    Quick Exit
  </button>
</template>
