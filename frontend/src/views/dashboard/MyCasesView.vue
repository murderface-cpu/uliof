<script setup>
import { onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import { useCasesStore } from '@/stores/cases'
import { Filter, Plus, FileText } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppSelect from '@/components/base/AppSelect.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppPagination from '@/components/base/AppPagination.vue'
import { SETTLEMENT_ZONES, CASE_TYPES } from '@/utils/constants'

const { t } = useI18n()
const store = useCasesStore()
const search = ref('')
const status = ref('')
const type = ref('')
const zone = ref('')
const page = ref(1)

const statusOptions = [
  { value: '', label: 'All statuses' },
  ...['intake','assessment','active','referred','escalated','resolved','closed'].map((s) => ({ value: s, label: t('case.status.' + s) })),
]
const typeOptions = [
  { value: '', label: 'All types' },
  ...CASE_TYPES.map((c) => ({ value: c.value, label: t('case.type.' + c.value) })),
]
const zoneOptions = [
  { value: '', label: 'All zones' },
  ...SETTLEMENT_ZONES.map((z) => ({ value: z.value, label: z.labelEn })),
]

const load = async () => {
  await store.fetchCases({
    page: page.value,
    search: search.value,
    status: status.value,
    type: type.value,
    settlement_zone: zone.value,
    ordering: '-created_at',
  })
}
onMounted(load)
watch([search, status, type, zone], () => { page.value = 1; load() })
</script>

<template>
  <div class="container-page py-8">
    <div class="flex items-center justify-between mb-4 flex-wrap gap-3">
      <h1 class="section-heading">{{ t('dashboard.myCases') }}</h1>
      <RouterLink :to="{ name: 'intake' }" class="btn btn-primary">
        <Plus class="w-4 h-4" /> {{ t('nav.submitCase') }}
      </RouterLink>
    </div>

    <AppCard padding="md" class="mb-4">
      <div class="grid md:grid-cols-5 gap-3">
        <div class="md:col-span-2">
          <AppInput v-model="search" placeholder="Search case #, title, location" />
        </div>
        <AppSelect v-model="status" :options="statusOptions" />
        <AppSelect v-model="type" :options="typeOptions" />
        <AppSelect v-model="zone" :options="zoneOptions" />
      </div>
    </AppCard>

    <AppCard padding="none">
      <div v-if="store.isLoading" class="p-6 text-center text-basalt-500">{{ t('common.loading') }}</div>
      <div v-else-if="store.cases.length === 0" class="p-12 text-center text-basalt-500">
        <FileText class="w-12 h-12 mx-auto mb-3 opacity-40" />
        {{ t('dashboard.noCases') }}
      </div>
      <table v-else class="w-full text-sm">
        <thead class="bg-ivory-200/50 text-xs uppercase tracking-wider text-basalt-500">
          <tr>
            <th class="text-left px-4 py-2">Case #</th>
            <th class="text-left px-4 py-2">Type</th>
            <th class="text-left px-4 py-2">Status</th>
            <th class="text-left px-4 py-2">Severity</th>
            <th class="text-left px-4 py-2">Zone</th>
            <th class="text-left px-4 py-2">Opened</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-basalt-50">
          <tr v-for="c in store.cases" :key="c.id" class="hover:bg-ivory-100/50">
            <td class="px-4 py-3">
              <RouterLink :to="{ name: 'case-detail', params: { id: c.id } }" class="text-clay-400 font-medium">
                {{ c.case_number }}
              </RouterLink>
            </td>
            <td class="px-4 py-3">{{ $t('case.type.' + c.type) }}</td>
            <td class="px-4 py-3">
              <span class="badge" :class="`badge-${c.status === 'active' ? 'teal' : c.status === 'escalated' ? 'red' : c.status === 'resolved' || c.status === 'closed' ? 'basalt' : 'clay'}`">
                {{ $t('case.status.' + c.status) }}
              </span>
            </td>
            <td class="px-4 py-3">
              <span class="badge" :class="`badge-${c.severity === 'critical' ? 'red' : c.severity === 'high' ? 'amber' : 'basalt'}`">
                {{ $t('case.severity.' + c.severity) }}
              </span>
            </td>
            <td class="px-4 py-3">{{ c.settlement_zone }}</td>
            <td class="px-4 py-3 text-basalt-500">{{ new Date(c.created_at).toLocaleDateString() }}</td>
          </tr>
        </tbody>
      </table>
    </AppCard>

    <div v-if="store.pagination?.total_pages > 1" class="mt-4 flex justify-center">
      <AppPagination :meta="store.pagination" @change="(p) => { page = p; load() }" />
    </div>
  </div>
</template>
