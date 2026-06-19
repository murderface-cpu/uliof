<script setup>
import { useI18n } from 'vue-i18n'
import { Languages } from 'lucide-vue-next'

const { locale, t } = useI18n()
const toggle = () => {
  locale.value = locale.value === 'en' ? 'sw' : 'en'
  try { localStorage.setItem('hy_lang', locale.value) } catch {}
}
</script>

<template>
  <button
    @click="toggle"
    class="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium rounded border border-basalt-100 hover:bg-basalt-50"
    :aria-label="t('common.language')"
  >
    <Languages class="w-3.5 h-3.5" />
    {{ locale === 'en' ? 'EN' : 'SW' }}
  </button>
</template>
