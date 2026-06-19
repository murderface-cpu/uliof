<script setup>
import { onMounted, ref, watch, onUnmounted } from 'vue'
import { useI18n } from 'vue-i18n'
import L from 'leaflet'
import { useReferralStore } from '@/stores/resources'
import { NAKURU_CENTER, DEFAULT_MAP_ZOOM, SETTLEMENT_POLYGONS } from '@/utils/constants'
import { Phone, Mail, Globe, MapPin, Clock } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppSelect from '@/components/base/AppSelect.vue'

const { t } = useI18n()
const store = useReferralStore()
const mapEl = ref(null)
let map = null
let markersLayer = null

const filters = ref({ org_type: '', is_24hr: '' })

const orgTypeOptions = [
  { value: '', label: 'All services' },
  { value: 'legal_aid', label: 'Legal Aid' },
  { value: 'shelter', label: 'Shelter' },
  { value: 'hospital', label: 'Hospital' },
  { value: 'police', label: 'Police' },
  { value: 'ngo', label: 'NGO' },
  { value: 'cbo', label: 'CBO' },
  { value: 'government', label: 'Government' },
]

const selected = ref(null)

onMounted(async () => {
  await store.fetchMap()
  initMap()
})

onUnmounted(() => {
  if (map) { map.remove(); map = null }
})

const initMap = () => {
  if (!mapEl.value) return
  map = L.map(mapEl.value).setView([NAKURU_CENTER.lat, NAKURU_CENTER.lng], DEFAULT_MAP_ZOOM)
  L.tileLayer(import.meta.env.VITE_MAPS_TILE_URL || 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap',
    maxZoom: 19,
  }).addTo(map)
  // Settlement polygons
  SETTLEMENT_POLYGONS.forEach(p => {
    L.polygon(p.coords, { color: '#5C2F14', weight: 1, fillColor: '#C47A52', fillOpacity: 0.08 })
      .bindTooltip(p.name, { permanent: false, direction: 'center' })
      .addTo(map)
  })
  renderMarkers()
}

const renderMarkers = () => {
  if (!map) return
  if (markersLayer) markersLayer.remove()
  markersLayer = L.layerGroup().addTo(map)
  store.map.features.forEach(f => {
    const [lng, lat] = f.geometry.coordinates
    const marker = L.marker([lat, lng])
      .bindPopup(`
        <div class="font-semibold text-clay-800">${f.properties.name}</div>
        <div class="text-xs text-basalt-500 mb-1">${f.properties.org_type} · ${f.properties.settlement_zone || 'Nakuru'}</div>
        ${f.properties.phone ? `<div class="text-xs">📞 ${f.properties.phone}</div>` : ''}
        ${f.properties.is_24hr ? '<div class="text-xs text-teal-600 font-medium">Open 24/7</div>' : ''}
      `)
    markersLayer.addLayer(marker)
    marker.on('click', () => { selected.value = f.properties })
  })
}

watch(filters, async () => {
  await store.fetchMap({
    org_type: filters.value.org_type,
    is_24hr: filters.value.is_24hr === '' ? undefined : filters.value.is_24hr,
  })
  renderMarkers()
}, { deep: true })
</script>

<template>
  <div class="container-page py-8">
    <div class="mb-6">
      <h1 class="section-heading">{{ t('map.title') }}</h1>
      <p class="muted mt-1">{{ t('map.subtitle') }}</p>
    </div>

    <div class="grid lg:grid-cols-3 gap-6">
      <div class="lg:col-span-1 space-y-4">
        <AppCard padding="md">
          <h2 class="font-display text-clay-800 font-bold mb-3">{{ t('map.filter') }}</h2>
          <div class="space-y-3">
            <AppSelect v-model="filters.org_type" :options="orgTypeOptions" :label="t('map.serviceType')" />
            <label class="flex items-center gap-2 text-sm">
              <input v-model="filters.is_24hr" type="checkbox" :true-value="'true'" :false-value="''" class="rounded" />
              <span>{{ t('map.available24h') }}</span>
            </label>
          </div>
        </AppCard>

        <AppCard v-if="selected" padding="md">
          <h3 class="font-display text-lg text-clay-800 font-bold mb-2">{{ selected.name }}</h3>
          <p class="text-xs text-basalt-500 mb-3">{{ selected.org_type }} · {{ selected.settlement_zone || 'Nakuru' }}</p>
          <div class="space-y-1.5 text-sm text-basalt-700">
            <p v-if="selected.phone" class="flex items-center gap-2"><Phone class="w-4 h-4 text-basalt-500" /> <a :href="`tel:${selected.phone}`" class="link-quiet">{{ selected.phone }}</a></p>
            <p v-if="selected.is_24hr" class="flex items-center gap-2 text-teal-600"><Clock class="w-4 h-4" /> Open 24/7</p>
            <p v-if="selected.services?.length" class="text-xs text-basalt-500 mt-2">Services: {{ selected.services.join(', ') }}</p>
          </div>
          <a
            :href="`https://www.google.com/maps/dir/?api=1&destination=${selected.lat},${selected.lng}`"
            target="_blank" rel="noopener"
            class="mt-3 btn btn-sm btn-outline w-full"
          >
            <MapPin class="w-3.5 h-3.5" /> {{ t('map.directions') }}
          </a>
        </AppCard>
        <p v-else class="text-sm text-basalt-500 italic">{{ t('map.selectPin') }}</p>
      </div>

      <div class="lg:col-span-2">
        <div ref="mapEl" class="h-[600px] rounded shadow-card"></div>
      </div>
    </div>
  </div>
</template>
