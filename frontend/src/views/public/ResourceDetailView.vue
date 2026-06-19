<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { resourceService } from '@/services/resourceService'
import { ArrowLeft, Download, Calendar, Eye } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppSkeleton from '@/components/base/AppSkeleton.vue'
import { fromNow } from '@/utils/formatters'

const route = useRoute()
const resource = ref(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await resourceService.get(route.params.slug)
    resource.value = res.data
    // Fire and forget view counter
    resourceService.incrementView(route.params.slug).catch(() => {})
  } catch {} finally { loading.value = false }
})
</script>

<template>
  <div class="container-narrow py-12">
    <RouterLink :to="{ name: 'resources' }" class="inline-flex items-center gap-1 text-sm text-clay-400 hover:text-clay-600 mb-6">
      <ArrowLeft class="w-4 h-4" /> {{ $t('resources.backToList') }}
    </RouterLink>

    <div v-if="loading"><AppSkeleton :lines="8" /></div>
    <article v-else-if="resource">
      <div class="text-xs uppercase tracking-wider text-teal-600 mb-2">{{ resource.category_name }}</div>
      <h1 class="text-3xl md:text-4xl font-display font-bold text-clay-800 mb-3 leading-tight">{{ resource.title }}</h1>
      <p v-if="resource.title_sw" class="text-lg italic text-basalt-500 mb-4">{{ resource.title_sw }}</p>

      <div class="flex flex-wrap items-center gap-4 text-xs text-basalt-500 mb-8 pb-6 border-b border-basalt-50">
        <span class="inline-flex items-center gap-1"><Calendar class="w-3.5 h-3.5" /> {{ fromNow(resource.created_at) }}</span>
        <span class="inline-flex items-center gap-1"><Eye class="w-3.5 h-3.5" /> {{ resource.view_count || 0 }} views</span>
        <span v-if="resource.author_email" class="inline-flex items-center gap-1">By {{ resource.author_email }}</span>
        <a v-if="resource.download_url" :href="resource.download_url" target="_blank" rel="noopener" class="ml-auto inline-flex items-center gap-1 text-teal-600 font-medium">
          <Download class="w-4 h-4" /> {{ $t('resources.downloadPdf') }}
        </a>
      </div>

      <div class="prose max-w-none text-basalt-800 leading-relaxed whitespace-pre-line">{{ resource.body }}</div>

      <AppCard class="mt-8 bg-ivory-200/50" padding="md">
        <p class="text-sm text-basalt-500">
          This article is informational and does not constitute legal advice. For case-specific guidance, please contact a paralegal or legal aid clinic.
        </p>
      </AppCard>
    </article>
    <p v-else class="text-center text-basalt-500 py-12">Resource not found.</p>
  </div>
</template>
