<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useCasesStore } from '@/stores/cases'
import { useUiStore } from '@/stores/ui'
import { ChevronRight, Send, ShieldOff, Copy, Check } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppTextarea from '@/components/base/AppTextarea.vue'
import AppSelect from '@/components/base/AppSelect.vue'
import AppButton from '@/components/base/AppButton.vue'
import EmergencyBanner from '@/components/shared/EmergencyBanner.vue'
import { SETTLEMENT_ZONES, CASE_TYPES } from '@/utils/constants'

const { t } = useI18n()
const store = useCasesStore()
const ui = useUiStore()
const router = useRouter()

const step = ref(1)
const submitted = ref(false)
const trackingToken = ref('')
const caseNumber = ref('')
const copied = ref(false)
const totalSteps = 4

const form = ref({
  type: 'gbv',
  severity: 'medium',
  title: '',
  description: '',
  settlement_zone: '',
  location_detail: '',
  incident_at: '',
  needs: {
    legal_aid: false, shelter: false, medical: false,
    counselling: false, police_report: false,
  },
  contact_preference: '',
  best_contact_time: '',
})

const errors = ref({})
const typeOptions = computed(() => CASE_TYPES.map((c) => ({ value: c.value, label: t('case.type.' + c.value) })))
const zoneOptions = computed(() => SETTLEMENT_ZONES.map((z) => ({ value: z.value, label: z.labelEn })))
const severityOptions = [
  { value: 'low', label: t('case.severity.low') },
  { value: 'medium', label: t('case.severity.medium') },
  { value: 'high', label: t('case.severity.high') },
  { value: 'critical', label: t('case.severity.critical') },
]

const validate = () => {
  errors.value = {}
  if (!form.value.settlement_zone) errors.value.settlement_zone = t('errors.required')
  if (step.value === 2) {
    if (!form.value.description || form.value.description.length < 30) errors.value.description = t('errors.minLength', { n: 30 })
  }
  return Object.keys(errors.value).length === 0
}

const next = () => { if (validate()) step.value = Math.min(step.value + 1, totalSteps) }
const prev = () => step.value = Math.max(step.value - 1, 1)

const submit = async () => {
  try {
    const res = await store.createAnonymousCase({
      ...form.value,
      is_anonymous: true,
      needs: { ...form.value.needs, other_needs: form.value.contact_preference ? `pref:${form.value.contact_preference} best:${form.value.best_contact_time}` : '' },
    })
    trackingToken.value = res.tracking_token
    caseNumber.value = res.case_number
    submitted.value = true
  } catch (err) {
    ui.error(err.response?.data?.message || 'Submission failed.')
  }
}

const copy = async () => {
  try { await navigator.clipboard.writeText(trackingToken.value); copied.value = true; setTimeout(() => copied.value = false, 2000) } catch {}
}
</script>

<template>
  <div class="container-narrow py-8">
    <EmergencyBanner />
    <div class="bg-clay-50 border border-clay-200 rounded p-3 mb-4 flex items-start gap-2 text-sm text-clay-800">
      <ShieldOff class="w-4 h-4 mt-0.5 shrink-0" />
      <span>{{ t('intake.anonymousWarning') }}</span>
    </div>

    <div v-if="!submitted">
      <h1 class="section-heading mb-2">Report Safely</h1>
      <p class="muted mb-6">No account needed. We will issue a tracking token when you submit.</p>

      <div class="mb-4 h-1.5 bg-basalt-50 rounded overflow-hidden">
        <div class="h-full bg-clay-400 transition-all" :style="{ width: `${(step / totalSteps) * 100}%` }"></div>
      </div>

      <AppCard padding="lg">
        <div v-if="step === 1" class="space-y-4">
          <AppSelect v-model="form.type" :options="typeOptions" :label="t('intake.caseType')" required />
          <div class="grid sm:grid-cols-2 gap-3">
            <AppSelect v-model="form.severity" :options="severityOptions" label="Severity" />
            <AppInput v-model="form.incident_at" type="datetime-local" :label="t('intake.incidentDate')" />
          </div>
          <AppSelect v-model="form.settlement_zone" :options="zoneOptions" :label="t('intake.settlementZone')" required :error="errors.settlement_zone" />
          <AppInput v-model="form.location_detail" :label="t('intake.addressDetail')" />
        </div>
        <div v-else-if="step === 2" class="space-y-4">
          <AppInput v-model="form.title" label="Short title (optional)" />
          <AppTextarea
            v-model="form.description" :label="t('intake.describe')" :rows="8"
            required :error="errors.description" :hint="t('intake.describeHelp')"
          />
        </div>
        <div v-else-if="step === 3" class="space-y-3">
          <p class="text-sm text-basalt-500">{{ t('intake.needs') }}</p>
          <div class="grid sm:grid-cols-2 gap-2">
            <label v-for="(label, key) in {
              legal_aid: t('intake.needLegal'),
              shelter: t('intake.needShelter'),
              medical: t('intake.needMedical'),
              counselling: t('intake.needCounselling'),
              police_report: t('intake.needPolice'),
            }" :key="key" class="flex items-center gap-2 p-3 rounded border border-basalt-50 hover:bg-basalt-50/50">
              <input v-model="form.needs[key]" type="checkbox" />
              <span class="text-sm">{{ label }}</span>
            </label>
          </div>
        </div>
        <div v-else-if="step === 4" class="space-y-4">
          <p class="text-sm text-basalt-500">Optional - if you'd like us to follow up.</p>
          <AppInput v-model="form.contact_preference" label="How can we contact you? (email/phone - leave blank for no contact)" />
          <AppInput v-model="form.best_contact_time" :label="t('intake.bestTime')" />
        </div>
        <div class="mt-6 flex items-center justify-between">
          <AppButton variant="ghost" :disabled="step === 1" @click="prev">{{ t('common.back') }}</AppButton>
          <AppButton v-if="step < totalSteps" @click="next">{{ t('common.next') }} <ChevronRight class="w-4 h-4" /></AppButton>
          <AppButton v-else variant="teal" :loading="store.submitting" @click="submit">
            <Send class="w-4 h-4" /> {{ t('intake.submit') }}
          </AppButton>
        </div>
      </AppCard>
    </div>

    <div v-else class="text-center">
      <div class="w-16 h-16 mx-auto rounded-full bg-teal-50 text-teal-400 flex items-center justify-center mb-4">
        <Check class="w-8 h-8" />
      </div>
      <h1 class="section-heading mb-2">{{ t('intake.successTitle') }}</h1>
      <p class="muted mb-6 max-w-md mx-auto">{{ t('intake.successBody') }}</p>
      <AppCard padding="md" class="max-w-md mx-auto text-left">
        <p class="text-xs text-basalt-500 mb-1">Case number</p>
        <p class="font-mono text-sm mb-4">{{ caseNumber }}</p>
        <p class="text-xs text-basalt-500 mb-1">{{ t('intake.tokenLabel') }}</p>
        <div class="flex items-center gap-2">
          <code class="flex-1 p-2 bg-basalt-50 rounded text-xs break-all">{{ trackingToken }}</code>
          <AppButton size="sm" variant="outline" @click="copy">
            <Check v-if="copied" class="w-3.5 h-3.5" /><Copy v-else class="w-3.5 h-3.5" />
            {{ copied ? 'Copied' : 'Copy' }}
          </AppButton>
        </div>
      </AppCard>
      <div class="mt-6 flex justify-center gap-3">
        <AppButton variant="outline" @click="$router.push({ name: 'track-case' })">Track this case</AppButton>
        <AppButton @click="$router.push({ name: 'home' })">Back to home</AppButton>
      </div>
    </div>
  </div>
</template>
