<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { cmsService } from '@/services/resourceService'
import { RouterLink } from 'vue-router'
import AppCard from '@/components/base/AppCard.vue'
import AppSkeleton from '@/components/base/AppSkeleton.vue'

const route = useRoute()
const page = ref(null)
const loading = ref(true)

const load = async () => {
  loading.value = true
  try {
    const res = await cmsService.getPage(route.params.slug)
    page.value = res.data
  } catch { page.value = null }
  finally { loading.value = false }
}

onMounted(load)
watch(() => route.params.slug, load)
</script>

<template>
  <div class="container-narrow py-12">
    <RouterLink to="/" class="text-sm text-clay-400 hover:text-clay-600 inline-flex items-center gap-1 mb-4">← Home</RouterLink>
    <div v-if="loading"><AppSkeleton :lines="6" /></div>
    <article v-else-if="page">
      <h1 class="text-3xl md:text-4xl font-display font-bold text-clay-800 mb-4 leading-tight">{{ page.title }}</h1>
      <p v-if="page.meta_description" class="text-sm text-basalt-500 italic mb-6">{{ page.meta_description }}</p>
      <div class="prose max-w-none text-basalt-800 leading-relaxed whitespace-pre-line">{{ page.body }}</div>
    </article>
    <AppCard v-else padding="lg" class="text-center">
      <h2 class="font-display text-xl text-clay-800 mb-2">Page not found</h2>
      <p class="text-sm text-basalt-500 mb-4">This page doesn't exist or has been moved.</p>
      <RouterLink to="/" class="btn btn-primary">Back to home</RouterLink>
    </AppCard>
  </div>
</template>
