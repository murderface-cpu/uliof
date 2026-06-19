<script setup>
import { onMounted, computed } from 'vue'
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '@/stores/auth'
import { useCasesStore } from '@/stores/cases'
import { useAnalyticsStore } from '@/stores/resources'
import { LayoutDashboard, FileText, BarChart2, Plus, Users, AlertTriangle, BookOpen, Send } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'

const { t } = useI18n()
const auth = useAuthStore()
const cases = useCasesStore()
const analytics = useAnalyticsStore()

onMounted(async () => {
  cases.setFilters({})
  await cases.fetchCases({ page_size: 5, ordering: '-created_at' })
  analytics.fetchImpactSummary()
})

const myCount = computed(() => cases.pagination?.count || 0)
const summary = computed(() => analytics.impactSummary || {})

const widgets = computed(() => {
  const out = []
  out.push({ key: 'my', label: t('dashboard.myCases'), value: myCount.value, to: { name: 'dashboard.cases' }, icon: FileText, roles: ['__all__'] })
  if (auth.hasRole('case_officer', 'superadmin', 'paralegal')) {
    out.push({ key: 'critical', label: t('dashboard.critical'), value: summary.value.by_zone?.reduce((a, z) => a + (z.active || 0), 0) || 0, icon: AlertTriangle, roles: ['case_officer', 'superadmin', 'paralegal'] })
  }
  if (auth.hasRole('field_officer', 'superadmin', 'case_officer')) {
    out.push({ key: 'closed', label: t('dashboard.closed'), value: summary.value.closed_cases || 0, icon: BarChart2, roles: ['field_officer', 'superadmin', 'case_officer'] })
  }
  if (auth.hasRole('donor', 'superadmin', 'case_officer')) {
    out.push({ key: 'women', label: t('impact.womenReached'), value: summary.value.women_reached || 0, icon: Users, roles: ['donor', 'superadmin', 'case_officer'] })
  }
  return out
})
</script>

<template>
  <div class="container-page py-8">
    <div class="flex items-center justify-between mb-6 flex-wrap gap-3">
      <div>
        <h1 class="section-heading">{{ t('dashboard.title') }}</h1>
        <p class="muted">{{ t('dashboard.welcome', { name: auth.user?.full_name || auth.user?.email }) }}</p>
      </div>
      <RouterLink :to="{ name: 'intake' }" class="btn btn-primary">
        <Plus class="w-4 h-4" /> {{ t('nav.submitCase') }}
      </RouterLink>
    </div>

    <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
      <RouterLink
        v-for="w in widgets" :key="w.key"
        :to="w.to || '#'" class="card card-hoverable p-5"
      >
        <div class="flex items-start justify-between">
          <div>
            <div class="text-xs uppercase tracking-wider text-basalt-500">{{ w.label }}</div>
            <div class="text-3xl font-display font-bold text-clay-800 mt-1">{{ w.value }}</div>
          </div>
          <component :is="w.icon" class="w-6 h-6 text-clay-400" />
        </div>
      </RouterLink>
    </div>

    <div class="grid lg:grid-cols-3 gap-6">
      <AppCard padding="md" class="lg:col-span-2">
        <div class="flex items-center justify-between mb-3">
          <h2 class="font-display text-lg text-clay-800 font-bold">Recent cases</h2>
          <RouterLink :to="{ name: 'dashboard.cases' }" class="text-clay-400 text-sm">View all →</RouterLink>
        </div>
        <div v-if="cases.isLoading" class="text-sm text-basalt-500">{{ t('common.loading') }}</div>
        <div v-else-if="cases.cases.length === 0" class="text-sm text-basalt-500">
          {{ t('dashboard.noCases') }}
          <RouterLink :to="{ name: 'intake' }" class="text-clay-400 ml-1">{{ t('dashboard.submitFirst') }}</RouterLink>
        </div>
        <ul v-else class="divide-y divide-basalt-50">
          <li v-for="c in cases.cases.slice(0, 5)" :key="c.id" class="py-3 flex items-center justify-between">
            <div>
              <RouterLink :to="{ name: 'case-detail', params: { id: c.id } }" class="font-medium text-clay-800 hover:text-clay-600">
                {{ c.case_number }}
              </RouterLink>
              <div class="text-xs text-basalt-500">{{ c.title || c.location_detail || c.settlement_zone }}</div>
            </div>
            <span class="badge" :class="`badge-${c.severity === 'critical' ? 'red' : c.severity === 'high' ? 'amber' : 'basalt'}`">
              {{ $t('case.severity.' + c.severity) }}
            </span>
          </li>
        </ul>
      </AppCard>

      <AppCard padding="md">
        <h2 class="font-display text-lg text-clay-800 font-bold mb-3">Quick actions</h2>
        <div class="space-y-2">
          <RouterLink :to="{ name: 'intake' }" class="btn btn-outline w-full justify-start">
            <Send class="w-4 h-4" /> {{ t('nav.submitCase') }}
          </RouterLink>
          <RouterLink v-if="auth.hasRole('field_officer', 'superadmin', 'case_officer')"
                      :to="{ name: 'dashboard.field' }" class="btn btn-outline w-full justify-start">
            <FileText class="w-4 h-4" /> {{ t('dashboard.fieldReport') }}
          </RouterLink>
          <RouterLink v-if="auth.hasRole('case_officer', 'superadmin', 'donor', 'paralegal')"
                      :to="{ name: 'dashboard.impact' }" class="btn btn-outline w-full justify-start">
            <BarChart2 class="w-4 h-4" /> {{ t('dashboard.impact') }}
          </RouterLink>
          <RouterLink :to="{ name: 'resources' }" class="btn btn-outline w-full justify-start">
            <BookOpen class="w-4 h-4" /> Browse resources
          </RouterLink>
        </div>
      </AppCard>
    </div>
  </div>
</template>
