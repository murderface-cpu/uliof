<script setup>
import { onMounted, computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useEventsStore } from '@/stores/resources'
import { eventService } from '@/services/resourceService'
import { Calendar, MapPin, Users, Video, X } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppButton from '@/components/base/AppButton.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppModal from '@/components/base/AppModal.vue'
import { useUiStore } from '@/stores/ui'
import { formatDateTime } from '@/utils/formatters'

const { t } = useI18n()
const store = useEventsStore()
const ui = useUiStore()
const registerOpen = ref(false)
const selected = ref(null)
const form = ref({ name: '', email: '', phone: '' })
const submitting = ref(false)

onMounted(() => store.fetchAll())

const events = computed(() => store.events)

const openRegister = (ev) => { selected.value = ev; form.value = { name: '', email: '', phone: '' }; registerOpen.value = true }
const closeRegister = () => { registerOpen.value = false; selected.value = null }

const submit = async () => {
  if (!selected.value) return
  submitting.value = true
  try {
    await eventService.register(selected.value.id, form.value)
    ui.success('You are registered. See you there!')
    closeRegister()
  } catch (err) {
    ui.error(err.response?.data?.message || 'Registration failed.')
  } finally { submitting.value = false }
}
</script>

<template>
  <div class="container-page py-12">
    <div class="mb-6">
      <h1 class="section-heading">{{ t('events.title') }}</h1>
      <p class="muted mt-1">{{ t('events.subtitle') }}</p>
    </div>

    <div v-if="store.isLoading" class="space-y-4">
      <AppCard v-for="i in 3" :key="i" class="h-32"><div class="animate-pulse h-full bg-basalt-50 rounded"></div></AppCard>
    </div>
    <div v-else class="space-y-4">
      <AppCard v-for="ev in events" :key="ev.id" hoverable padding="md">
        <div class="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
          <div class="flex-1">
            <div class="text-xs uppercase tracking-wider text-teal-600 mb-1">{{ ev.event_type }}</div>
            <h3 class="font-display text-xl text-clay-800 font-bold mb-1 leading-tight">{{ ev.title }}</h3>
            <p class="text-sm text-basalt-500 mb-3 line-clamp-2">{{ ev.description }}</p>
            <div class="flex flex-wrap items-center gap-3 text-xs text-basalt-500">
              <span class="inline-flex items-center gap-1"><Calendar class="w-3.5 h-3.5" /> {{ formatDateTime(ev.start_datetime) }}</span>
              <span class="inline-flex items-center gap-1"><MapPin class="w-3.5 h-3.5" /> {{ ev.location }}</span>
              <span v-if="ev.is_online" class="inline-flex items-center gap-1 text-teal-600"><Video class="w-3.5 h-3.5" /> {{ t('events.online') }}</span>
              <span class="inline-flex items-center gap-1"><Users class="w-3.5 h-3.5" /> {{ ev.seats_taken }}/{{ ev.capacity }}</span>
            </div>
          </div>
          <div class="shrink-0">
            <AppButton
              v-if="ev.is_upcoming"
              :disabled="ev.seats_remaining <= 0"
              :variant="ev.seats_remaining <= 0 ? 'secondary' : 'primary'"
              @click="openRegister(ev)"
            >
              {{ ev.seats_remaining <= 0 ? t('events.full') : t('events.registerCta') }}
            </AppButton>
            <span v-else class="text-xs text-basalt-500">Past event</span>
          </div>
        </div>
      </AppCard>
    </div>

    <AppModal v-model="registerOpen" :title="t('events.registerTitle')" size="md">
      <div v-if="selected" class="space-y-3">
        <p class="text-sm text-basalt-500">{{ selected.title }} — {{ formatDateTime(selected.start_datetime) }}</p>
        <AppInput v-model="form.name" :label="t('events.registerName')" required />
        <AppInput v-model="form.email" type="email" :label="t('events.registerEmail')" />
        <AppInput v-model="form.phone" :label="t('events.registerPhone')" />
      </div>
      <template #footer>
        <AppButton variant="ghost" @click="closeRegister">{{ t('common.cancel') }}</AppButton>
        <AppButton :loading="submitting" @click="submit">{{ t('events.registerSubmit') }}</AppButton>
      </template>
    </AppModal>
  </div>
</template>
