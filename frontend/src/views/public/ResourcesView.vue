<script setup>
import { ref, onMounted, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useResourcesStore } from '@/stores/resources'
import { Search, FileText, BookOpen, Download } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppPagination from '@/components/base/AppPagination.vue'
import AppSkeleton from '@/components/base/AppSkeleton.vue'
import { storeToRefs } from 'pinia'

const { t } = useI18n()
const store = useResourcesStore()
const { categories, isLoading, pagination } = storeToRefs(store)
const search = ref('')
const activeCategory = ref('')

const fetch = async (page = 1) => {
  await store.fetchResources({ search: search.value, category: activeCategory.value, page })
}

onMounted(async () => {
  await store.fetchCategories()
  await fetch()
})

const onSearch = () => fetch(1)
const onCategory = (slug) => {
  activeCategory.value = activeCategory.value === slug ? '' : slug
  fetch(1)
}
</script>

<template>
  <div class="container-page py-12">
    <div class="mb-6">
      <h1 class="section-heading">{{ t('resources.title') }}</h1>
      <p class="muted mt-1">{{ t('resources.subtitle') }}</p>
    </div>

    <div class="card p-4 mb-6">
      <div class="flex flex-col md:flex-row gap-3">
        <div class="flex-1">
          <AppInput v-model="search" :placeholder="t('resources.search')" @keyup.enter="onSearch">
            <template #default>
              <Search class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-basalt-500" />
            </template>
          </AppInput>
        </div>
      </div>
      <div class="mt-3 flex flex-wrap gap-2">
        <button
          class="badge"
          :class="activeCategory === '' ? 'badge-clay' : 'badge-basalt hover:bg-basalt-100'"
          @click="onCategory('')"
        >
          {{ t('resources.filterAll') }}
        </button>
        <button
          v-for="c in categories"
          :key="c.id"
          class="badge"
          :class="activeCategory === c.slug ? 'badge-clay' : 'badge-basalt hover:bg-basalt-100'"
          @click="onCategory(c.slug)"
        >
          {{ c.name }}
        </button>
      </div>
    </div>

    <div v-if="isLoading" class="grid md:grid-cols-3 gap-5">
      <AppCard v-for="i in 6" :key="i"><AppSkeleton :lines="4" /></AppCard>
    </div>
    <div v-else-if="store.resources.length === 0" class="card p-12 text-center text-basalt-500">
      <BookOpen class="w-12 h-12 mx-auto mb-3 opacity-40" />
      {{ t('resources.noResults') }}
    </div>
    <div v-else class="grid md:grid-cols-3 gap-5">
      <RouterLink
        v-for="r in store.resources"
        :key="r.id"
        :to="{ name: 'resource-detail', params: { slug: r.slug } }"
        class="card card-hoverable p-5 block"
      >
        <div class="text-xs uppercase tracking-wider text-teal-600 mb-1">{{ r.category_name }}</div>
        <h3 class="font-display text-lg text-clay-800 font-bold mb-2 leading-tight">{{ r.title }}</h3>
        <p class="text-sm text-basalt-500 line-clamp-3 mb-3">{{ r.summary }}</p>
        <div class="flex items-center justify-between text-xs text-basalt-500">
          <span class="flex items-center gap-1"><FileText class="w-3.5 h-3.5" /> {{ r.view_count || 0 }} views</span>
          <a v-if="r.download_url" :href="r.download_url" target="_blank" rel="noopener" class="inline-flex items-center gap-1 text-teal-600" @click.stop>
            <Download class="w-3.5 h-3.5" /> PDF
          </a>
        </div>
      </RouterLink>
    </div>

    <div v-if="pagination.total_pages > 1" class="mt-6 flex justify-center">
      <AppPagination :meta="pagination" @change="(p) => fetch(p)" />
    </div>
  </div>
</template>
