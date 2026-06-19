<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useCasesStore } from '@/stores/cases'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { caseService } from '@/services/caseService'
import { referralService } from '@/services/resourceService'
import { ArrowLeft, Send, AlertTriangle, ShieldCheck, FileText, Plus, Upload, ExternalLink, Users } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppButton from '@/components/base/AppButton.vue'
import AppTextarea from '@/components/base/AppTextarea.vue'
import AppSelect from '@/components/base/AppSelect.vue'
import AppModal from '@/components/base/AppModal.vue'
import { formatDateTime, fromNow } from '@/utils/formatters'

const { t } = useI18n()
const route = useRoute()
const store = useCasesStore()
const auth = useAuthStore()
const ui = useUiStore()

const c = ref(null)
const updates = ref([])
const safety = ref(null)
const newNote = ref('')
const submitting = ref(false)
const referOpen = ref(false)
const referForm = ref({ referred_to: '', referral_type: 'general', notes: '' })
const organisations = ref([])

const canManage = computed(() => auth.hasRole('superadmin', 'case_officer', 'paralegal', 'field_officer'))

const load = async () => {
  try {
    const res = await caseService.get(route.params.id)
    c.value = res.data
    const u = await caseService.getUpdates(route.params.id)
    updates.value = u.data
    try {
      const s = await caseService.getSafety(route.params.id)
      safety.value = s.data
    } catch { safety.value = null }
  } catch (err) {
    ui.error('Case not found.')
  }
}

onMounted(load)

const addNote = async () => {
  if (!newNote.value) return
  submitting.value = true
  try {
    const u = await caseService.addUpdate(c.value.id, { note: newNote.value, update_type: 'note' })
    updates.value = [u.data, ...updates.value]
    newNote.value = ''
    ui.success('Update added.')
  } catch (err) {
    ui.error('Failed to add update.')
  } finally { submitting.value = false }
}

const escalate = async () => {
  try { await caseService.escalate(c.value.id, 'Escalated via dashboard.'); await load(); ui.success('Case escalated.') }
  catch { ui.error('Failed.') }
}
const close = async () => {
  try { await caseService.close(c.value.id, 'Closed via dashboard.'); await load(); ui.success('Case closed.') }
  catch { ui.error('Failed.') }
}
const reopen = async () => {
  try { await caseService.reopen(c.value.id); await load(); ui.success('Case reopened.') }
  catch { ui.error('Failed.') }
}

const fileInput = ref(null)
const onUploadClick = () => fileInput.value?.click()
const onFile = async (e) => {
  const file = e.target.files?.[0]
  if (!file) return
  try {
    const fd = new FormData()
    fd.append('file', file)
    await caseService.uploadDocument(c.value.id, fd)
    await load()
    ui.success('Document uploaded.')
  } catch (err) {
    ui.error(err.response?.data?.message || 'Upload failed.')
  } finally { e.target.value = '' }
}

const openRefer = async () => {
  referOpen.value = true
  if (organisations.value.length === 0) {
    const r = await referralService.organisations()
    organisations.value = r || []
  }
}
const submitRefer = async () => {
  try {
    await caseService.refer(c.value.id, referForm.value)
    await load()
    referOpen.value = false
    ui.success('Referral created.')
  } catch (err) { ui.error(err.response?.data?.message || 'Failed.') }
}
</script>

<template>
  <div class="container-page py-8">
    <RouterLink to="/dashboard/cases" class="inline-flex items-center gap-1 text-sm text-clay-400 mb-3">
      <ArrowLeft class="w-4 h-4" /> Back to cases
    </RouterLink>

    <div v-if="!c" class="text-center text-basalt-500 py-12">Loading…</div>
    <div v-else>
      <div class="flex items-start justify-between flex-wrap gap-3 mb-4">
        <div>
          <div class="text-xs text-basalt-500 font-mono">{{ c.case_number }}</div>
          <h1 class="font-display text-2xl text-clay-800 font-bold">{{ c.title || c.case_number }}</h1>
          <div class="flex flex-wrap items-center gap-2 mt-2 text-xs">
            <span class="badge badge-teal">{{ $t('case.status.' + c.status) }}</span>
            <span class="badge" :class="`badge-${c.severity === 'critical' ? 'red' : c.severity === 'high' ? 'amber' : 'basalt'}`">
              {{ $t('case.severity.' + c.severity) }}
            </span>
            <span class="badge badge-basalt">{{ $t('case.type.' + c.type) }}</span>
            <span class="badge badge-basalt">{{ c.settlement_zone }}</span>
          </div>
        </div>
        <div v-if="canManage" class="flex items-center gap-2 flex-wrap">
          <AppButton v-if="c.status !== 'closed' && c.status !== 'resolved'" variant="outline" size="sm" @click="escalate">
            <AlertTriangle class="w-3.5 h-3.5" /> {{ t('case.escalate') }}
          </AppButton>
          <AppButton v-if="c.status === 'active' || c.status === 'escalated' || c.status === 'referred'" variant="outline" size="sm" @click="close">
            {{ t('case.close') }}
          </AppButton>
          <AppButton v-if="c.status === 'closed' || c.status === 'resolved'" variant="outline" size="sm" @click="reopen">
            {{ t('case.reopen') }}
          </AppButton>
          <AppButton variant="primary" size="sm" @click="openRefer">
            <Users class="w-3.5 h-3.5" /> Refer
          </AppButton>
        </div>
      </div>

      <div class="grid lg:grid-cols-3 gap-6">
        <div class="lg:col-span-2 space-y-6">
          <AppCard padding="md">
            <h2 class="font-display text-clay-800 font-bold mb-2">Description</h2>
            <p class="text-sm text-basalt-700 whitespace-pre-line">{{ c.description }}</p>
            <p v-if="c.location_detail" class="text-xs text-basalt-500 mt-3">📍 {{ c.location_detail }}</p>
          </AppCard>

          <AppCard padding="md">
            <h2 class="font-display text-clay-800 font-bold mb-3">{{ t('case.timeline') }}</h2>
            <div v-if="canManage" class="mb-4 flex items-end gap-2">
              <div class="flex-1">
                <AppTextarea v-model="newNote" :placeholder="t('case.updatePlaceholder')" :rows="2" />
              </div>
              <AppButton :loading="submitting" @click="addNote"><Send class="w-4 h-4" /></AppButton>
            </div>
            <ul v-if="updates.length" class="space-y-3 relative pl-6 border-l-2 border-clay-50">
              <li v-for="u in updates" :key="u.id" class="relative">
                <span class="absolute -left-[9px] top-1 w-4 h-4 rounded-full bg-clay-400 border-2 border-white"></span>
                <p class="text-sm text-basalt-700">{{ u.note }}</p>
                <p class="text-xs text-basalt-500 mt-0.5">
                  {{ u.author_email || 'System' }} · {{ fromNow(u.created_at) }} · {{ u.update_type }}
                </p>
              </li>
            </ul>
            <p v-else class="text-sm text-basalt-500 italic">No updates yet.</p>
          </AppCard>

          <AppCard padding="md">
            <div class="flex items-center justify-between mb-3">
              <h2 class="font-display text-clay-800 font-bold">{{ t('case.documents') }}</h2>
              <AppButton v-if="canManage" variant="outline" size="sm" @click="onUploadClick">
                <Upload class="w-3.5 h-3.5" /> {{ t('case.upload') }}
              </AppButton>
              <input ref="fileInput" type="file" class="hidden" accept=".pdf,.jpg,.jpeg,.png" @change="onFile" />
            </div>
            <ul v-if="c.documents?.length" class="space-y-1.5">
              <li v-for="d in c.documents" :key="d.id" class="flex items-center gap-2 text-sm">
                <FileText class="w-4 h-4 text-basalt-500" />
                <a :href="d.file_url" target="_blank" rel="noopener" class="text-clay-400 hover:underline">
                  {{ d.original_filename || 'document' }}
                </a>
                <span class="text-xs text-basalt-500 ml-auto">{{ d.size_bytes ? Math.round(d.size_bytes / 1024) + ' KB' : '' }}</span>
              </li>
            </ul>
            <p v-else class="text-sm text-basalt-500 italic">No documents attached.</p>
          </AppCard>
        </div>

        <div class="space-y-6">
          <AppCard v-if="safety" padding="md" class="bg-amber-50/40">
            <h2 class="font-display text-clay-800 font-bold mb-2">{{ t('case.safety') }}</h2>
            <ul class="text-sm space-y-1">
              <li v-for="(label, key) in {
                immediate_danger: '⚠️ Immediate danger',
                shelter_needed: '🏠 Shelter',
                medical_needed: '🩺 Medical',
                legal_aid_needed: '⚖️ Legal aid',
                counselling_needed: '💬 Counselling',
                police_report_needed: '🚓 Police report',
              }" :key="key" class="flex items-center gap-2">
                <ShieldCheck v-if="safety[key]" class="w-4 h-4 text-teal-600" />
                <span v-else class="w-4 h-4 rounded-full border border-basalt-200"></span>
                <span :class="safety[key] ? 'text-basalt-800' : 'text-basalt-400 line-through'">{{ label }}</span>
              </li>
            </ul>
            <p v-if="safety.other_needs" class="text-xs text-basalt-500 mt-2">{{ safety.other_needs }}</p>
          </AppCard>

          <AppCard padding="md">
            <h2 class="font-display text-clay-800 font-bold mb-2">{{ t('case.referrals') }}</h2>
            <ul v-if="c.referrals?.length" class="space-y-2 text-sm">
              <li v-for="r in c.referrals" :key="r.id" class="p-2 bg-ivory-200/50 rounded">
                <div class="font-medium">{{ r.referred_to_name }}</div>
                <div class="text-xs text-basalt-500">{{ r.referral_type }} · {{ r.status }}</div>
              </li>
            </ul>
            <p v-else class="text-sm text-basalt-500 italic">No referrals yet.</p>
          </AppCard>

          <AppCard padding="md">
            <h2 class="font-display text-clay-800 font-bold mb-2">Details</h2>
            <dl class="text-sm space-y-1.5">
              <div class="flex justify-between"><dt class="text-basalt-500">Assigned to</dt><dd>{{ c.assigned_officer_name || '—' }}</dd></div>
              <div class="flex justify-between"><dt class="text-basalt-500">Anonymous</dt><dd>{{ c.is_anonymous ? 'Yes' : 'No' }}</dd></div>
              <div class="flex justify-between"><dt class="text-basalt-500">Opened</dt><dd>{{ formatDateTime(c.created_at) }}</dd></div>
              <div v-if="c.closed_at" class="flex justify-between"><dt class="text-basalt-500">Closed</dt><dd>{{ formatDateTime(c.closed_at) }}</dd></div>
            </dl>
          </AppCard>
        </div>
      </div>
    </div>

    <AppModal v-model="referOpen" title="Refer this case" size="md">
      <div class="space-y-3">
        <AppSelect
          v-model="referForm.referred_to"
          :options="organisations.map((o) => ({ value: o.id, label: o.name }))"
          label="Organisation" required
        />
        <AppInput v-model="referForm.referral_type" label="Referral type" />
        <AppTextarea v-model="referForm.notes" label="Notes" :rows="3" />
      </div>
      <template #footer>
        <AppButton variant="ghost" @click="referOpen = false">Cancel</AppButton>
        <AppButton variant="primary" @click="submitRefer">Create referral</AppButton>
      </template>
    </AppModal>
  </div>
</template>
