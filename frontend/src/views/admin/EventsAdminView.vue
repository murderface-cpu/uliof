<script setup>
import { onMounted, ref } from 'vue'
import { useEventsStore } from '@/stores/resources'
import AppCard from '@/components/base/AppCard.vue'
import { formatDateTime } from '@/utils/formatters'
import { Calendar } from 'lucide-vue-next'

const store = useEventsStore()
const loading = ref(true)
onMounted(async () => { try { await store.fetchAll() } finally { loading.value = false } })
</script>

<template>
  <div class="container-page py-8">
    <h1 class="section-heading mb-4">Event Management</h1>
    <div v-if="loading" class="text-center text-basalt-500 py-8">Loading…</div>
    <div v-else class="space-y-3">
      <AppCard v-for="ev in store.events" :key="ev.id" padding="md">
        <div class="flex items-start justify-between">
          <div>
            <h3 class="font-display text-clay-800 font-bold">{{ ev.title }}</h3>
            <p class="text-sm text-basalt-500 mt-1 flex items-center gap-2">
              <Calendar class="w-3.5 h-3.5" /> {{ formatDateTime(ev.start_datetime) }} · {{ ev.settlement_zone || 'Online' }}
            </p>
            <p class="text-xs text-basalt-500 mt-1">Registrations: {{ ev.seats_taken }} / {{ ev.capacity }}</p>
          </div>
          <span class="badge" :class="ev.is_published ? 'badge-teal' : 'badge-basalt'">
            {{ ev.is_published ? 'Published' : 'Draft' }}
          </span>
        </div>
      </AppCard>
    </div>
  </div>
</template>
