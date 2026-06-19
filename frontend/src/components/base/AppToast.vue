<script setup>
import { useUiStore } from '@/stores/ui'
import { CheckCircle2, AlertCircle, Info, AlertTriangle, X } from 'lucide-vue-next'
import { storeToRefs } from 'pinia'

const ui = useUiStore()
const { toasts } = storeToRefs(ui)

const variantClass = {
  success: 'bg-teal-50 border-teal-400 text-teal-700',
  error:   'bg-red-50 border-red-400 text-red-700',
  warning: 'bg-amber-50 border-amber-300 text-amber-700',
  info:    'bg-ivory-100 border-clay-400 text-clay-800',
}
const icons = { success: CheckCircle2, error: AlertCircle, warning: AlertTriangle, info: Info }
</script>

<template>
  <div class="fixed top-4 right-4 z-50 space-y-2 max-w-sm" role="region" aria-label="Notifications">
    <transition-group name="toast">
      <div
        v-for="t in toasts"
        :key="t.id"
        :class="['flex items-start gap-2 p-3 rounded border shadow-card', variantClass[t.variant] || variantClass.info]"
        role="alert"
      >
        <component :is="icons[t.variant] || Info" class="w-5 h-5 mt-0.5 shrink-0" />
        <div class="flex-1 min-w-0">
          <p v-if="t.title" class="font-medium text-sm">{{ t.title }}</p>
          <p class="text-sm">{{ t.message }}</p>
        </div>
        <button class="opacity-60 hover:opacity-100" @click="ui.dismissToast(t.id)" aria-label="Dismiss">
          <X class="w-4 h-4" />
        </button>
      </div>
    </transition-group>
  </div>
</template>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.25s ease; }
.toast-enter-from { opacity: 0; transform: translateX(20px); }
.toast-leave-to   { opacity: 0; transform: translateX(20px); }
</style>
