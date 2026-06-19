<script setup>
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useCasesStore } from '@/stores/cases'
import { useUiStore } from '@/stores/ui'
import { Search, FileSearch } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppButton from '@/components/base/AppButton.vue'
import { formatDateTime } from '@/utils/formatters'

const { t } = useI18n()
const store = useCasesStore()
const ui = useUiStore()
const token = ref('')
const result = ref(null)
const notFound = ref(false)

const submit = async () => {
  if (!token.value) { ui.error('Please enter your tracking token.'); return }
  notFound.value = false
  result.value = null
  try {
    const res = await store.trackAnonymous(token.value)
    result.value = res
  } catch (err) {
    if (err.response?.status === 404) notFound.value = true
    else ui.error(err.response?.data?.message || 'Lookup failed.')
  }
}
</script>

<template>
  <div class="container-narrow py-12">
    <h1 class="section-heading mb-2">Track your case</h1>
    <p class="muted mb-6">Enter the tracking token we gave you when you submitted your report.</p>

    <AppCard padding="md">
      <form @submit.prevent="submit" class="flex flex-col sm:flex-row gap-2">
        <div class="flex-1">
          <AppInput v-model="token" placeholder="Paste your tracking token" />
        </div>
        <AppButton type="submit">
          <Search class="w-4 h-4" /> Track
        </AppButton>
      </form>
    </AppCard>

    <div v-if="notFound" class="mt-6 card p-6 text-center text-basalt-500">
      <FileSearch class="w-10 h-10 mx-auto mb-2 opacity-50" />
      No case found for that token. Please check and try again.
    </div>

    <AppCard v-if="result" padding="md" class="mt-6">
      <h2 class="font-display text-lg text-clay-800 font-bold mb-3">Case {{ result.case_number }}</h2>
      <dl class="grid sm:grid-cols-2 gap-2 text-sm mb-4">
        <div><dt class="text-basalt-500">Type</dt><dd class="font-medium">{{ $t('case.type.' + result.type) }}</dd></div>
        <div><dt class="text-basalt-500">Status</dt><dd class="font-medium">{{ $t('case.status.' + result.status) }}</dd></div>
        <div><dt class="text-basalt-500">Zone</dt><dd class="font-medium">{{ result.settlement_zone }}</dd></div>
        <div><dt class="text-basalt-500">Submitted</dt><dd class="font-medium">{{ formatDateTime(result.created_at) }}</dd></div>
      </dl>
      <h3 class="font-display text-clay-800 font-bold mb-2 text-sm">Updates</h3>
      <div v-if="result.updates?.length === 0" class="text-sm text-basalt-500">No updates yet.</div>
      <ul v-else class="space-y-2">
        <li v-for="(u, i) in result.updates" :key="i" class="text-sm p-2 bg-ivory-200/40 rounded">
          <span class="text-xs text-basalt-500">{{ formatDateTime(u.created_at) }} · {{ u.update_type }}</span>
          <p class="text-basalt-700 mt-0.5">{{ u.note }}</p>
        </li>
      </ul>
    </AppCard>
  </div>
</template>
