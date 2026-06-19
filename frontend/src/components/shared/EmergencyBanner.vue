<script setup>
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { Phone, X } from 'lucide-vue-next'
import { useRouter } from 'vue-router'

const { t } = useI18n()
const dismissed = ref(false)
const router = useRouter()
</script>

<template>
  <div
    v-if="!dismissed"
    class="bg-amber-50 border-b border-amber-300 text-amber-700 px-4 py-2 flex items-center gap-3 text-sm"
    role="status"
  >
    <Phone class="w-4 h-4 shrink-0" />
    <p class="flex-1">
      <strong>National GBV Hotline: 1195</strong> · Free, confidential, 24/7.
      <router-link to="/emergency" class="font-medium underline ml-1">More emergency contacts</router-link>
    </p>
    <button class="opacity-60 hover:opacity-100" @click="dismissed = true" aria-label="Dismiss">
      <X class="w-4 h-4" />
    </button>
  </div>
</template>
