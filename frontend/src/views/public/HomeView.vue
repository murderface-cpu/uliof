<script setup>
import { onMounted, computed } from 'vue'
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAnalyticsStore, useEventsStore, useResourcesStore, useCmsStore } from '@/stores/resources'
import { AlertOctagon, FileText, MapPin, ShieldAlert, ArrowRight, Calendar, BookOpen, Heart } from 'lucide-vue-next'
import { storeToRefs } from 'pinia'

const { t } = useI18n()
const analytics = useAnalyticsStore()
const events = useEventsStore()
const resources = useResourcesStore()
const cms = useCmsStore()
const { hero } = storeToRefs(cms)

onMounted(async () => {
  await Promise.all([
    analytics.fetchKpi(),
    events.fetchUpcoming(),
    resources.fetchFeatured(),
    cms.fetchActiveHero(),
  ])
})

const quickActions = computed(() => [
  { icon: AlertOctagon, label: t('quickActions.emergency'), to: '/emergency', variant: 'red' },
  { icon: ShieldAlert,  label: t('quickActions.report'),    to: '/get-help/report-safely', variant: 'clay' },
  { icon: BookOpen,     label: t('quickActions.rights'),    to: '/resources', variant: 'teal' },
  { icon: MapPin,       label: t('quickActions.find'),      to: '/referral-map', variant: 'teal' },
])

const kpiCards = computed(() => {
  const k = analytics.kpi || {}
  return [
    { label: t('impact.womenReached'),     value: k.women_reached || 0 },
    { label: t('impact.casesResolved'),    value: k.cases_resolved || 0 },
    { label: t('impact.settlements'),      value: k.settlements_covered || 0 },
    { label: t('impact.partners'),         value: k.partner_organisations || 0 },
    { label: t('impact.resources'),        value: k.resources_published || 0 },
  ]
})
</script>

<template>
  <div>
    <!-- Hero -->
    <section class="relative bg-clay-800 text-ivory-100 overflow-hidden">
      <div class="absolute inset-0 opacity-10 bg-[radial-gradient(circle_at_30%_50%,#EFB84A,transparent_50%)]"></div>
      <div class="container-page py-16 md:py-24 relative">
        <div class="max-w-3xl">
          <span class="inline-block px-3 py-1 text-xs font-semibold tracking-wider uppercase rounded-full bg-amber-300 text-clay-800 mb-4">Haki Yetu - Our Rights</span>
          <h1 class="heading-hero text-ivory-100 font-bold mb-4">
            {{ hero?.headline || t('hero.headline') }}
          </h1>
          <p class="text-lg text-ivory-100/80 mb-2 max-w-2xl italic font-display">
            {{ hero?.headline_sw || t('hero.headlineSw') }}
          </p>
          <p class="text-base text-ivory-100/90 mb-8 max-w-2xl">
            {{ hero?.tagline || t('hero.tagline') }}
          </p>
          <div class="flex flex-wrap gap-3">
            <RouterLink to="/get-help" class="btn btn-lg bg-amber-300 text-clay-800 hover:bg-amber-400">
              {{ t('hero.ctaPrimary') }} <ArrowRight class="w-4 h-4" />
            </RouterLink>
            <RouterLink to="/get-help/report-safely" class="btn btn-lg border border-ivory-100/40 text-ivory-100 hover:bg-ivory-100/10">
              <ShieldAlert class="w-4 h-4" /> {{ t('hero.ctaSecondary') }}
            </RouterLink>
          </div>
        </div>
      </div>
    </section>

    <!-- Quick actions strip -->
    <section class="bg-white border-b border-basalt-50">
      <div class="container-page py-8">
        <div class="grid grid-cols-2 md:grid-cols-4 gap-3">
          <RouterLink
            v-for="qa in quickActions"
            :key="qa.label"
            :to="qa.to"
            :class="[
              'card card-hoverable p-4 flex flex-col items-start gap-2 group',
              qa.variant === 'red' ? 'hover:border-red-300' : qa.variant === 'teal' ? 'hover:border-teal-400' : 'hover:border-clay-400',
            ]"
          >
            <component
              :is="qa.icon"
              :class="[
                'w-7 h-7',
                qa.variant === 'red' ? 'text-red-600' : qa.variant === 'teal' ? 'text-teal-400' : 'text-clay-400',
              ]"
            />
            <span class="font-medium text-sm text-basalt-800 group-hover:text-clay-800">{{ qa.label }}</span>
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- Impact counter bar -->
    <section class="bg-ivory-200/40 py-12">
      <div class="container-page">
        <div class="text-center mb-8">
          <h2 class="section-heading">{{ t('impact.title') }}</h2>
          <p class="muted mt-1">{{ t('impact.subtitle') }}</p>
        </div>
        <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div v-for="k in kpiCards" :key="k.label" class="card p-4 text-center">
            <div class="text-3xl font-bold font-display text-clay-800">{{ k.value.toLocaleString() }}</div>
            <div class="text-xs text-basalt-500 mt-1 uppercase tracking-wider">{{ k.label }}</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Featured resources -->
    <section class="py-16">
      <div class="container-page">
        <div class="flex items-end justify-between mb-6">
          <div>
            <h2 class="section-heading">{{ t('featuredResources.title') }}</h2>
            <p class="muted mt-1">{{ t('featuredResources.subtitle') }}</p>
          </div>
          <RouterLink to="/resources" class="text-clay-400 text-sm font-medium inline-flex items-center gap-1">
            {{ t('featuredResources.viewAll') }} <ArrowRight class="w-4 h-4" />
          </RouterLink>
        </div>
        <div class="grid md:grid-cols-3 gap-5">
          <RouterLink
            v-for="r in (resources._rawResources || [])"
            :key="r.id"
            :to="{ name: 'resource-detail', params: { slug: r.slug } }"
            class="card card-hoverable p-5 block"
          >
            <div class="text-xs uppercase tracking-wider text-teal-600 mb-1">{{ r.category_name }}</div>
            <h3 class="font-display text-lg text-clay-800 font-bold mb-2 leading-tight">{{ r.title }}</h3>
            <p class="text-sm text-basalt-500 line-clamp-3">{{ r.summary }}</p>
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- Upcoming events -->
    <section class="py-16 bg-ivory-200/40">
      <div class="container-page">
        <div class="flex items-end justify-between mb-6">
          <div>
            <h2 class="section-heading">{{ t('upcomingEvents.title') }}</h2>
            <p class="muted mt-1">{{ t('upcomingEvents.subtitle') }}</p>
          </div>
          <RouterLink to="/events" class="text-clay-400 text-sm font-medium inline-flex items-center gap-1">
            {{ t('upcomingEvents.viewAll') }} <ArrowRight class="w-4 h-4" />
          </RouterLink>
        </div>
        <div class="grid md:grid-cols-3 gap-5">
          <div v-for="ev in (events._rawUpcoming || [])" :key="ev.id" class="card p-5">
            <div class="text-xs text-amber-700 mb-1 uppercase tracking-wider">{{ ev.event_type }}</div>
            <h3 class="font-display text-lg text-clay-800 font-bold mb-1 leading-tight">{{ ev.title }}</h3>
            <p class="text-sm text-basalt-500 line-clamp-2 mb-2">{{ ev.description }}</p>
            <div class="text-xs text-basalt-500 flex items-center gap-2">
              <Calendar class="w-3.5 h-3.5" />
              {{ new Date(ev.start_datetime).toLocaleDateString() }}
              <MapPin class="w-3.5 h-3.5 ml-2" /> {{ ev.settlement_zone || 'Online' }}
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>
