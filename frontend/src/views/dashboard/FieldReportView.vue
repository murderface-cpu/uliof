<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useUiStore } from '@/stores/ui'
import { reportService } from '@/services/resourceService'
import { Send } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppSelect from '@/components/base/AppSelect.vue'
import AppTextarea from '@/components/base/AppTextarea.vue'
import AppButton from '@/components/base/AppButton.vue'
import { SETTLEMENT_ZONES } from '@/utils/constants'

const { t } = useI18n()
const ui = useUiStore()
const today = new Date().toISOString().slice(0, 10)

const form = ref({
  settlement_zone: '',
  report_date: today,
  households_reached: 0,
  women_engaged: 0,
  incidents_documented: 0,
  services_provided: [],
  challenges: '',
  recommendations: '',
})
const submitting = ref(false)
const submitted = ref(false)

const zoneOptions = [{ value: '', label: 'Select…' }, ...SETTLEMENT_ZONES.map((z) => ({ value: z.value, label: z.labelEn }))]
const serviceOptions = ['Counselling', 'Legal aid referral', 'Medical referral', 'Safety planning', 'Group education', 'Outreach', 'Shelter placement']

const submit = async () => {
  submitting.value = true
  try {
    await reportService.createFieldReport(form.value)
    ui.success('Field report submitted. Thank you!')
    submitted.value = true
  } catch (err) {
    ui.error(err.response?.data?.message || 'Failed.')
  } finally { submitting.value = false }
}
</script>

<template>
  <div class="container-narrow py-8">
    <h1 class="section-heading mb-2">{{ $t('dashboard.fieldReport') }}</h1>
    <p class="muted mb-6">Submit your field activity. Reports help us measure programme reach and identify gaps.</p>

    <AppCard v-if="!submitted" padding="lg">
      <form @submit.prevent="submit" class="space-y-4">
        <div class="grid sm:grid-cols-2 gap-3">
          <AppSelect v-model="form.settlement_zone" :options="zoneOptions" label="Settlement zone" required />
          <AppInput v-model="form.report_date" type="date" label="Report date" required />
        </div>
        <div class="grid sm:grid-cols-3 gap-3">
          <AppInput v-model.number="form.households_reached" type="number" min="0" label="Households reached" />
          <AppInput v-model.number="form.women_engaged" type="number" min="0" label="Women engaged" />
          <AppInput v-model.number="form.incidents_documented" type="number" min="0" label="Incidents documented" />
        </div>
        <div>
          <label class="label">Services provided (check all that apply)</label>
          <div class="grid sm:grid-cols-2 gap-2 mt-2">
            <label v-for="s in serviceOptions" :key="s" class="flex items-center gap-2 p-2 rounded border border-basalt-50 hover:bg-basalt-50/50 text-sm">
              <input v-model="form.services_provided" type="checkbox" :value="s" />
              {{ s }}
            </label>
          </div>
        </div>
        <AppTextarea v-model="form.challenges" label="Challenges encountered" :rows="3" />
        <AppTextarea v-model="form.recommendations" label="Recommendations" :rows="3" />
        <AppButton type="submit" :loading="submitting" block>
          <Send class="w-4 h-4" /> Submit report
        </AppButton>
      </form>
    </AppCard>

    <AppCard v-else padding="lg" class="text-center">
      <h2 class="font-display text-clay-800 font-bold mb-2">Report submitted</h2>
      <p class="text-sm text-basalt-500 mb-4">Thank you for your contribution to programme monitoring.</p>
      <AppButton variant="outline" @click="submitted = false; form.services_provided = []">Submit another</AppButton>
    </AppCard>
  </div>
</template>
