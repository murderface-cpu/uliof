<script setup>
import { onMounted, computed, ref } from 'vue'
import { Bar, Doughnut, Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale, LinearScale, BarElement, ArcElement, PointElement, LineElement,
  Title, Tooltip, Legend,
} from 'chart.js'
import { useAnalyticsStore, useReferralStore } from '@/stores/resources'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { reportService } from '@/services/resourceService'
import { Download, BarChart2 } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppButton from '@/components/base/AppButton.vue'

ChartJS.register(CategoryScale, LinearScale, BarElement, ArcElement, PointElement, LineElement, Title, Tooltip, Legend)

const { t } = { t: (k) => k }
const analytics = useAnalyticsStore()
const referral = useReferralStore()
const auth = useAuthStore()
const ui = useUiStore()

const loading = ref(true)

onMounted(async () => {
  try {
    await Promise.all([
      analytics.fetchKpi(),
      analytics.fetchImpactSummary(),
      referral.fetchMap(),
    ])
  } finally { loading.value = false }
})

const summary = computed(() => analytics.impactSummary || {})

const casesByMonth = computed(() => ({
  labels: (summary.value.by_month || []).map((m) => m.label),
  datasets: [{ label: 'Cases', data: (summary.value.by_month || []).map((m) => m.count), backgroundColor: '#C47A52' }],
}))

const casesByType = computed(() => ({
  labels: (summary.value.by_type || []).map((t) => t.type),
  datasets: [{
    data: (summary.value.by_type || []).map((t) => t.count),
    backgroundColor: ['#C47A52', '#1D9E8C', '#EFB84A', '#5C2F14', '#6B6760', '#9A9285', '#D8D4CC'],
  }],
}))

const casesByZone = computed(() => ({
  labels: (summary.value.by_zone || []).map((z) => z.settlement_zone || 'unknown'),
  datasets: [
    { label: 'Active', data: (summary.value.by_zone || []).map((z) => z.active), backgroundColor: '#1D9E8C' },
    { label: 'Closed', data: (summary.value.by_zone || []).map((z) => z.closed), backgroundColor: '#6B6760' },
  ],
}))

const generatePdf = async () => {
  try {
    const today = new Date()
    const ninety = new Date(today.getTime() - 90 * 24 * 3600 * 1000)
    const res = await reportService.generateDonorReport({
      title: `Programme Impact Report — ${today.toISOString().slice(0, 10)}`,
      period_start: ninety.toISOString().slice(0, 10),
      period_end: today.toISOString().slice(0, 10),
      narrative: 'Auto-generated programme impact summary from the dashboard.',
    })
    ui.success('Report queued for generation.')
  } catch (err) { ui.error(err.response?.data?.message || 'Failed.') }
}
</script>

<template>
  <div class="container-page py-8">
    <div class="flex items-center justify-between mb-6 flex-wrap gap-3">
      <div>
        <h1 class="section-heading">{{ $t('dashboard.impact') }}</h1>
        <p class="muted">Programme-wide metrics — last 12 months.</p>
      </div>
      <AppButton v-if="auth.hasRole('superadmin', 'donor')" variant="primary" @click="generatePdf">
        <Download class="w-4 h-4" /> Export donor report (PDF)
      </AppButton>
    </div>

    <div v-if="loading" class="text-center py-12 text-basalt-500">Loading…</div>
    <div v-else class="space-y-6">
      <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <AppCard padding="md">
          <p class="text-xs uppercase tracking-wider text-basalt-500">Women reached</p>
          <p class="text-3xl font-display font-bold text-clay-800 mt-1">{{ summary.women_reached || 0 }}</p>
        </AppCard>
        <AppCard padding="md">
          <p class="text-xs uppercase tracking-wider text-basalt-500">Active cases</p>
          <p class="text-3xl font-display font-bold text-clay-800 mt-1">{{ summary.active_cases || 0 }}</p>
        </AppCard>
        <AppCard padding="md">
          <p class="text-xs uppercase tracking-wider text-basalt-500">Closed cases</p>
          <p class="text-3xl font-display font-bold text-clay-800 mt-1">{{ summary.closed_cases || 0 }}</p>
        </AppCard>
        <AppCard padding="md">
          <p class="text-xs uppercase tracking-wider text-basalt-500">Referred</p>
          <p class="text-3xl font-display font-bold text-clay-800 mt-1">{{ summary.referred || 0 }}</p>
        </AppCard>
      </div>

      <div class="grid lg:grid-cols-2 gap-6">
        <AppCard padding="md">
          <h2 class="font-display text-clay-800 font-bold mb-3">Cases by month</h2>
          <div class="h-72"><Bar :data="casesByMonth" :options="{ responsive: true, maintainAspectRatio: false }" /></div>
        </AppCard>
        <AppCard padding="md">
          <h2 class="font-display text-clay-800 font-bold mb-3">By type</h2>
          <div class="h-72"><Doughnut :data="casesByType" :options="{ responsive: true, maintainAspectRatio: false }" /></div>
        </AppCard>
        <AppCard padding="md" class="lg:col-span-2">
          <h2 class="font-display text-clay-800 font-bold mb-3">By settlement zone</h2>
          <div class="h-72"><Bar :data="casesByZone" :options="{ responsive: true, maintainAspectRatio: false }" /></div>
        </AppCard>
      </div>
    </div>
  </div>
</template>
