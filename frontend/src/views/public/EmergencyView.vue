<script setup>
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { Phone, LogOut, MapPin } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'

const { t } = useI18n()
const location = ref(null)
const locationStatus = ref('')

onMounted(() => {
  // Update <meta name="robots"> to noindex
  let meta = document.querySelector('meta[name="robots"]')
  if (!meta) {
    meta = document.createElement('meta')
    meta.name = 'robots'
    document.head.appendChild(meta)
  }
  meta.content = 'noindex,nofollow'
})

const findNearestPolice = () => {
  if (!navigator.geolocation) { locationStatus.value = 'Geolocation not available.'; return }
  locationStatus.value = 'Locating…'
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      location.value = { lat: pos.coords.latitude, lng: pos.coords.longitude }
      locationStatus.value = ''
    },
    () => { locationStatus.value = 'Could not get your location. Call the general hotline 999 or 112.' }
  )
}

const onLeave = () => {
  try { localStorage.clear(); sessionStorage.clear(); window.history.replaceState(null,'', 'about:blank') } catch {}
  window.location.replace('https://www.google.com')
}

const contacts = [
  { key: 'nationalHotline',  name: t('emergency.nationalHotline'),   number: '1195',  note: 'Free, 24/7, confidential' },
  { key: 'countyUnit',       name: t('emergency.countyUnit'),         number: '+254 700 100 202', note: 'Nakuru County' },
  { key: 'amani',            name: t('emergency.amani'),              number: '+254 700 100 200', note: 'Kivumbini (Mon-Sat 8-6)' },
  { key: 'hospital',         name: t('emergency.hospital'),           number: '+254 700 100 201', note: 'GBV medical desk, 24/7' },
]
</script>

<template>
  <div class="container-narrow py-8">
    <div class="bg-red-50 border border-red-300 rounded p-4 mb-6 flex items-start gap-3">
      <LogOut class="w-5 h-5 text-red-600 mt-0.5 shrink-0" />
      <div class="flex-1">
        <h2 class="font-display text-lg text-red-700 font-bold mb-1">{{ t('emergency.leaveSite') }}</h2>
        <p class="text-sm text-red-700/90">{{ t('emergency.leaveHint') }}</p>
        <button @click="onLeave" class="mt-2 btn btn-sm btn-danger">
          <LogOut class="w-4 h-4" /> {{ t('emergency.leaveSite') }}
        </button>
      </div>
    </div>

    <h1 class="section-heading mb-2">{{ t('emergency.title') }}</h1>
    <p class="muted mb-6">{{ t('emergency.subtitle') }}</p>

    <div class="space-y-3 mb-6">
      <AppCard v-for="c in contacts" :key="c.key" hoverable padding="md">
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div>
            <div class="font-display text-clay-800 font-bold">{{ c.name }}</div>
            <div class="text-xs text-basalt-500 mt-0.5">{{ c.note }}</div>
          </div>
          <a :href="`tel:${c.number}`" class="btn btn-md btn-danger">
            <Phone class="w-4 h-4" /> {{ c.number }} <span class="text-xs opacity-80 ml-1">({{ t('emergency.callNow') }})</span>
          </a>
        </div>
      </AppCard>
    </div>

    <AppCard padding="md">
      <h2 class="font-display text-lg text-clay-800 font-bold mb-2">{{ t('emergency.police') }}</h2>
      <p class="text-sm text-basalt-500 mb-3">Find your nearest police station:</p>
      <div class="flex flex-wrap items-center gap-3">
        <button class="btn btn-primary" @click="findNearestPolice">
          <MapPin class="w-4 h-4" /> Use my location
        </button>
        <a v-if="location" :href="`https://www.google.com/maps/search/police+station/@${location.lat},${location.lng},14z`"
           target="_blank" rel="noopener" class="btn btn-outline">
          Open in Google Maps
        </a>
      </div>
      <p v-if="locationStatus" class="text-xs text-basalt-500 mt-2">{{ locationStatus }}</p>
    </AppCard>

    <div class="mt-6 flex justify-center">
      <button @click="onLeave" class="btn btn-md btn-danger">
        <LogOut class="w-4 h-4" /> {{ t('emergency.leaveSite') }}
      </button>
    </div>
  </div>
</template>
