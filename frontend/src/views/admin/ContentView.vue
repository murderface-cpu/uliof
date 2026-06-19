<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { useResourcesStore } from '@/stores/resources'
import AppCard from '@/components/base/AppCard.vue'
import { useUiStore } from '@/stores/ui'

const store = useResourcesStore()
const ui = useUiStore()
const loading = ref(true)

onMounted(async () => {
  try { await store.fetchResources({ page_size: 50 }) }
  catch (err) { ui.error('Failed to load.') }
  finally { loading.value = false }
})
</script>

<template>
  <div class="container-page py-8">
    <h1 class="section-heading mb-4">Content Management</h1>
    <AppCard padding="md" class="mb-4">
      <p class="text-sm text-basalt-500">Edit resource articles, pages, and the homepage hero. Use the buttons below to jump to specific sections.</p>
      <div class="flex flex-wrap gap-2 mt-3">
        <RouterLink to="/resources" class="btn btn-sm btn-outline">View all resources</RouterLink>
        <a href="/admin/" target="_blank" rel="noopener" class="btn btn-sm btn-outline">Django admin (advanced)</a>
      </div>
    </AppCard>
    <div v-if="loading" class="text-center text-basalt-500 py-8">Loading…</div>
    <AppCard v-else padding="none">
      <table class="w-full text-sm">
        <thead class="bg-ivory-200/50 text-xs uppercase tracking-wider text-basalt-500">
          <tr><th class="text-left px-4 py-2">Title</th><th class="text-left px-4 py-2">Category</th><th class="text-left px-4 py-2">Status</th></tr>
        </thead>
        <tbody class="divide-y divide-basalt-50">
          <tr v-for="r in store.resources" :key="r.id">
            <td class="px-4 py-3">
              <RouterLink :to="{ name: 'resource-detail', params: { slug: r.slug } }" class="text-clay-400 hover:underline">{{ r.title }}</RouterLink>
            </td>
            <td class="px-4 py-3">{{ r.category_name }}</td>
            <td class="px-4 py-3">
              <span class="badge" :class="r.is_published ? 'badge-teal' : 'badge-basalt'">
                {{ r.is_published ? 'Published' : 'Draft' }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </AppCard>
  </div>
</template>
