<script setup>
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { AlertOctagon, ShieldAlert, Scale, Home, Heart, BookOpen, ArrowRight, FileEdit } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'

const { t } = useI18n()

const paths = [
  { icon: AlertOctagon, key: 'immediateDanger', to: '/emergency',    variant: 'red' },
  { icon: ShieldAlert,  key: 'report',          to: '/get-help/report-safely', variant: 'clay' },
  { icon: Scale,        key: 'legal',           to: '/get-help/intake', variant: 'teal' },
  { icon: Home,         key: 'shelter',         to: '/referral-map',  variant: 'teal' },
  { icon: Heart,        key: 'health',          to: '/referral-map',  variant: 'clay' },
  { icon: BookOpen,     key: 'rights',          to: '/resources',     variant: 'teal' },
]
</script>

<template>
  <div class="container-page py-12">
    <div class="text-center mb-10">
      <h1 class="section-heading mb-2">{{ t('getHelp.title') }}</h1>
      <p class="muted max-w-2xl mx-auto">{{ t('getHelp.subtitle') }}</p>
    </div>

    <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
      <RouterLink v-for="p in paths" :key="p.key" :to="p.to" class="card card-hoverable p-6 block group">
        <component
          :is="p.icon"
          :class="['w-8 h-8 mb-3', p.variant === 'red' ? 'text-red-600' : p.variant === 'clay' ? 'text-clay-400' : 'text-teal-400']"
        />
        <h2 class="font-display text-lg text-clay-800 font-bold mb-1">{{ t('getHelp.' + p.key) }}</h2>
        <p class="text-sm text-basalt-500 mb-3">{{ t('getHelp.' + p.key + 'Desc') }}</p>
        <span class="text-clay-400 text-sm font-medium inline-flex items-center gap-1 group-hover:gap-2 transition-all">
          Continue <ArrowRight class="w-4 h-4" />
        </span>
      </RouterLink>
    </div>

    <AppCard class="mt-10 bg-amber-50 border-amber-300" padding="md">
      <div class="flex items-start gap-3">
        <FileEdit class="w-5 h-5 text-amber-700 mt-0.5 shrink-0" />
        <div>
          <h3 class="font-display text-amber-700 font-bold mb-1">Prefer to write to us?</h3>
          <p class="text-sm text-amber-700/90">
            You can <RouterLink to="/get-help/intake" class="underline">submit a case with an account</RouterLink>,
            or <RouterLink to="/get-help/report-safely" class="underline">report anonymously</RouterLink>.
            For immediate help, <RouterLink to="/emergency" class="underline font-medium">see emergency contacts</RouterLink>.
          </p>
        </div>
      </div>
    </AppCard>
  </div>
</template>
