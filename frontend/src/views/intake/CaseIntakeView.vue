<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useCasesStore } from '@/stores/cases'
import { useUiStore } from '@/stores/ui'
import { ChevronLeft, ChevronRight, Check, Send } from 'lucide-vue-next'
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
const form = ref({
  type: 'gbv',
  severity: 'medium',
  title: '',
  description: '',
  settlement_zone: '',
  location_detail: '',
  incident_at: '',
  is_anonymous: false,
  ongoing: false,
  in_danger: false,
  needs: {
    legal_aid: false, shelter: false, medical: false,
    counselling: false, police_report: false, other: false,
  },
  other_needs: '',
  contact_preference: 'email',
  best_contact_time: '',
  safe_contact: '',
})

const errors = ref({})
const totalSteps = 5

const stepLabels = computed(() => [
  t('intake.step1'), t('intake.step2'), t('intake.step3'),
  t('intake.step4'), t('intake.step5'),
])

const typeOptions = computed(() => CASE_TYPES.map((c) => ({ value: c.value, label: t('case.type.' + c.value) })))
const zoneOptions = computed(() => SETTLEMENT_ZONES.map((z) => ({ value: z.value, label: z.labelEn })))
const severityOptions = [
  { value: 'low', label: t('case.severity.low') },
  { value: 'medium', label: t('case.severity.medium') },
  { value: 'high', label: t('case.severity.high') },
  { value: 'critical', label: t('case.severity.critical') },
]
const contactOptions = [
  { value: 'email', label: 'Email' },
  { value: 'phone', label: 'Phone' },
  { value: 'in_person', label: 'In person' },
  { value: 'do_not_contact', label: 'Do not contact' },
]

const validateStep = () => {
  errors.value = {}
  if (step.value === 1) {
    if (!form.value.type) errors.value.type = t('errors.required')
    if (!form.value.settlement_zone) errors.value.settlement_zone = t('errors.required')
  }
  if (step.value === 2) {
    if (!form.value.description || form.value.description.length < 30) errors.value.description = t('errors.minLength', { n: 30 })
  }
  return Object.keys(errors.value).length === 0
}

const next = () => { if (validateStep()) step.value = Math.min(step.value + 1, totalSteps) }
const prev = () => step.value = Math.max(step.value - 1, 1)

const submit = async () => {
  try {
    const payload = {
      ...form.value,
      needs: { ...form.value.needs, other_needs: form.value.other_needs },
    }
    const created = await store.createCase(payload)
    ui.success('Case submitted.')
    router.push({ name: 'case-detail', params: { id: created.id } })
  } catch (err) {
    ui.error(err.response?.data?.message || 'Submission failed.')
  }
}
</script>

<template>
  <div class="container-narrow py-8">
    <EmergencyBanner />
    <h1 class="section-heading mb-2 mt-4">{{ t('intake.step1') }} → {{ t('intake.step5') }}</h1>
    <p class="muted mb-6">All information is encrypted and confidential.</p>

    <!-- Stepper -->
    <div class="mb-6">
      <div class="flex items-center justify-between text-xs text-basalt-500 mb-2">
        <span v-for="(s, i) in stepLabels" :key="i" :class="step >= i + 1 ? 'text-clay-400 font-medium' : ''">
          {{ i + 1 }}. {{ s }}
        </span>
      </div>
      <div class="h-1.5 bg-basalt-50 rounded overflow-hidden">
        <div class="h-full bg-clay-400 transition-all" :style="{ width: `${(step / totalSteps) * 100}%` }"></div>
      </div>
    </div>

    <AppCard padding="lg">
      <!-- Step 1: Type -->
      <div v-if="step === 1" class="space-y-4">
        <AppSelect v-model="form.type" :options="typeOptions" :label="t('intake.caseType')" required :error="errors.type" />
        <div class="grid sm:grid-cols-2 gap-3">
          <AppSelect v-model="form.severity" :options="severityOptions" :label="'Severity'" />
          <AppInput v-model="form.incident_at" type="datetime-local" :label="t('intake.incidentDate')" />
        </div>
        <AppSelect v-model="form.settlement_zone" :options="zoneOptions" :label="t('intake.settlementZone')" required :error="errors.settlement_zone" />
        <AppInput v-model="form.location_detail" :label="t('intake.addressDetail')" />
        <div class="grid sm:grid-cols-2 gap-3">
          <label class="flex items-center gap-2 text-sm">
            <input v-model="form.ongoing" type="checkbox" /> {{ t('intake.ongoing') }}
          </label>
          <label class="flex items-center gap-2 text-sm">
            <input v-model="form.in_danger" type="checkbox" /> {{ t('intake.inDanger') }}
          </label>
        </div>
        <div v-if="form.in_danger" class="p-3 rounded bg-red-50 border border-red-300 text-sm text-red-700">
          {{ t('intake.inDangerHelp') }} <router-link to="/emergency" class="font-semibold underline">Emergency contacts</router-link>
        </div>
      </div>

      <!-- Step 2: Description -->
      <div v-else-if="step === 2" class="space-y-4">
        <AppInput v-model="form.title" label="Case title (short summary)" placeholder="e.g. Eviction threat from landlord" />
        <AppTextarea
          v-model="form.description" :label="t('intake.describe')" :rows="8"
          required :error="errors.description" :hint="t('intake.describeHelp')"
        />
        <label class="flex items-center gap-2 text-sm">
          <input v-model="form.is_anonymous" type="checkbox" />
          Submit anonymously (no account will be linked to this case)
        </label>
      </div>

      <!-- Step 3: Needs -->
      <div v-else-if="step === 3" class="space-y-3">
        <p class="text-sm text-basalt-500">{{ t('intake.needs') }} (check all that apply)</p>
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
        <AppTextarea v-model="form.other_needs" label="Other needs" :rows="2" />
        <p class="text-xs text-basalt-500">{{ t('intake.uploadHelp') }}</p>
      </div>

      <!-- Step 4: Contact preferences -->
      <div v-else-if="step === 4" class="space-y-4">
        <AppSelect v-model="form.contact_preference" :options="contactOptions" :label="t('intake.preferredContact')" />
        <AppInput v-model="form.best_contact_time" :label="t('intake.bestTime')" placeholder="e.g. mornings, weekdays" />
        <AppInput v-model="form.safe_contact" :label="t('intake.safeContact')" placeholder="Name and phone (optional)" />
      </div>

      <!-- Step 5: Review -->
      <div v-else-if="step === 5" class="space-y-4">
        <h2 class="font-display text-lg text-clay-800 font-bold">{{ t('intake.reviewTitle') }}</h2>
        <dl class="grid sm:grid-cols-2 gap-2 text-sm">
          <div><dt class="text-basalt-500">Type</dt><dd class="font-medium">{{ t('case.type.' + form.type) }}</dd></div>
          <div><dt class="text-basalt-500">Severity</dt><dd class="font-medium">{{ t('case.severity.' + form.severity) }}</dd></div>
          <div><dt class="text-basalt-500">Zone</dt><dd class="font-medium">{{ form.settlement_zone }}</dd></div>
          <div><dt class="text-basalt-500">In danger?</dt><dd class="font-medium">{{ form.in_danger ? 'Yes' : 'No' }}</dd></div>
          <div class="sm:col-span-2"><dt class="text-basalt-500">Description</dt><dd class="text-basalt-700 whitespace-pre-line">{{ form.description }}</dd></div>
        </dl>
        <p class="text-xs text-basalt-500">
          By submitting, you confirm the information is true to the best of your knowledge. Your data is protected under the Kenya Data Protection Act 2019.
        </p>
      </div>

      <!-- Nav -->
      <div class="mt-6 flex items-center justify-between">
        <AppButton variant="ghost" :disabled="step === 1" @click="prev">
          <ChevronLeft class="w-4 h-4" /> {{ t('common.back') }}
        </AppButton>
        <AppButton v-if="step < totalSteps" variant="primary" @click="next">
          {{ t('common.next') }} <ChevronRight class="w-4 h-4" />
        </AppButton>
        <AppButton v-else variant="teal" :loading="store.submitting" @click="submit">
          <Send class="w-4 h-4" /> {{ t('intake.submit') }}
        </AppButton>
      </div>
    </AppCard>
  </div>
</template>
