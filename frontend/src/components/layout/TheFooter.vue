<script setup>
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useCmsStore } from '@/stores/resources'
import { onMounted, computed } from 'vue'
import { ShieldCheck, Mail, Phone } from 'lucide-vue-next'

const { t } = useI18n()
const cms = useCmsStore()
onMounted(() => cms.fetchAnnouncements())

const partnerLogos = [
  'UNICEF', 'UN Women', 'Kituo cha Sheria', 'CEDOVIP', 'Amani Counselling', 'Nakuru County',
]
const currentYear = new Date().getFullYear()
</script>

<template>
  <div>
    <!-- Partner logos strip -->
    <div class="bg-white border-t border-b border-basalt-50 py-6">
      <div class="container-page">
        <p class="text-center text-xs uppercase tracking-wider text-basalt-500 mb-3">Trusted partners</p>
        <div class="flex flex-wrap items-center justify-center gap-x-8 gap-y-3 opacity-60">
          <span v-for="p in partnerLogos" :key="p" class="font-display text-sm text-basalt-500">{{ p }}</span>
        </div>
      </div>
    </div>

    <footer class="bg-basalt-900 text-ivory-100">
      <div class="container-page py-12">
        <div class="grid md:grid-cols-4 gap-8">
          <div class="md:col-span-2">
            <div class="flex items-center gap-2 mb-3">
              <div class="w-9 h-9 rounded bg-clay-400 text-ivory-100 flex items-center justify-center font-display font-bold text-sm">H.Y.</div>
              <span class="font-display text-xl font-bold">Haki Yetu</span>
            </div>
            <p class="text-sm text-basalt-200 max-w-md">
              {{ t('hero.tagline') }}
            </p>
            <p class="text-xs text-basalt-300 mt-2">{{ t('footer.languagesNote') }}</p>
          </div>
          <div>
            <h4 class="font-display text-sm font-bold text-amber-300 mb-3">Quick Links</h4>
            <ul class="space-y-2 text-sm text-basalt-200">
              <li><RouterLink :to="{ name: 'get-help' }" class="hover:text-amber-300">{{ t('nav.getHelp') }}</RouterLink></li>
              <li><RouterLink :to="{ name: 'resources' }" class="hover:text-amber-300">{{ t('nav.resources') }}</RouterLink></li>
              <li><RouterLink :to="{ name: 'referral-map' }" class="hover:text-amber-300">{{ t('nav.referralMap') }}</RouterLink></li>
              <li><RouterLink :to="{ name: 'contact' }" class="hover:text-amber-300">{{ t('nav.contact') }}</RouterLink></li>
            </ul>
          </div>
          <div>
            <h4 class="font-display text-sm font-bold text-amber-300 mb-3">Legal</h4>
            <ul class="space-y-2 text-sm text-basalt-200">
              <li><RouterLink :to="{ name: 'page', params: { slug: 'about' } }" class="hover:text-amber-300">{{ t('footer.about') }}</RouterLink></li>
              <li><RouterLink :to="{ name: 'page', params: { slug: 'privacy-policy' } }" class="hover:text-amber-300">{{ t('footer.privacy') }}</RouterLink></li>
              <li><RouterLink :to="{ name: 'page', params: { slug: 'terms-of-service' } }" class="hover:text-amber-300">{{ t('footer.terms') }}</RouterLink></li>
              <li><RouterLink :to="{ name: 'page', params: { slug: 'safeguarding' } }" class="hover:text-amber-300">{{ t('footer.safeguarding') }}</RouterLink></li>
              <li><RouterLink :to="{ name: 'page', params: { slug: 'data-protection' } }" class="hover:text-amber-300">{{ t('footer.data') }}</RouterLink></li>
            </ul>
          </div>
        </div>
      </div>
      <div class="border-t border-basalt-800">
        <div class="container-page py-4 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-basalt-300">
          <p>© {{ currentYear }} Haki Yetu. {{ t('footer.rights').replace('© ' + currentYear + ' ', '') }}</p>
          <p class="flex items-center gap-2">
            <ShieldCheck class="w-3.5 h-3.5 text-teal-400" />
            <span class="inline-flex items-center gap-1">
              <span class="w-2 h-2 rounded-full bg-teal-400"></span>
              All systems operational
            </span>
            <span class="mx-1">·</span>
            <span>{{ t('footer.poweredBy') }}</span>
          </p>
        </div>
      </div>
    </footer>
  </div>
</template>
