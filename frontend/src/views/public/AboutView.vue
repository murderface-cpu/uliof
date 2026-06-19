<script setup>
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { cmsService } from '@/services/resourceService'

const { t } = useI18n()
const page = ref(null)
const loading = ref(true)
onMounted(async () => {
  try {
    const res = await cmsService.getPage('about')
    page.value = res.data
  } catch {} finally { loading.value = false }
})
</script>

<template>
  <div class="container-narrow py-12">
    <h1 class="section-heading mb-4">{{ t('nav.about') }}</h1>
    <div v-if="loading" class="space-y-2">
      <div class="h-4 bg-basalt-50 rounded animate-pulse"></div>
      <div class="h-4 bg-basalt-50 rounded animate-pulse w-5/6"></div>
      <div class="h-4 bg-basalt-50 rounded animate-pulse w-2/3"></div>
    </div>
    <article v-else class="prose max-w-none text-basalt-700 leading-relaxed whitespace-pre-line">
      {{ page?.body }}
    </article>
  </div>
</template>
