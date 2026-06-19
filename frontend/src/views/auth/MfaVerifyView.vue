<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { Shield, ArrowLeft } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppButton from '@/components/base/AppButton.vue'

const { t } = useI18n()
const auth = useAuthStore()
const ui = useUiStore()
const router = useRouter()

const code = ref('')
const submitting = ref(false)
const valid = computed(() => /^\d{6}$/.test(code.value))

const submit = async () => {
  if (!valid.value) { ui.error('Please enter the 6-digit code.'); return }
  submitting.value = true
  try {
    await auth.verifyMfa(code.value)
    ui.success('Verified.')
    router.push({ name: 'dashboard' })
  } catch (err) {
    ui.error(err.response?.data?.message || 'Verification failed.')
  } finally { submitting.value = false }
}
</script>

<template>
  <div class="min-h-[70vh] flex items-center justify-center py-12 px-4">
    <AppCard padding="lg" class="w-full max-w-md">
      <div class="text-center mb-6">
        <div class="w-12 h-12 mx-auto rounded-full bg-teal-50 text-teal-400 flex items-center justify-center mb-3">
          <Shield class="w-6 h-6" />
        </div>
        <h1 class="font-display text-2xl text-clay-800 font-bold">{{ t('auth.mfaTitle') }}</h1>
        <p class="text-sm text-basalt-500 mt-1">{{ t('auth.mfaSubtitle') }}</p>
        <p class="text-xs text-basalt-500 mt-1">{{ auth.mfaEmail }}</p>
      </div>
      <form @submit.prevent="submit" class="space-y-3">
        <AppInput v-model="code" :label="t('auth.mfaCode')" placeholder="123456" maxlength="6" inputmode="numeric" />
        <AppButton type="submit" :loading="submitting" :disabled="!valid" block size="lg">
          {{ t('auth.mfaVerify') }}
        </AppButton>
      </form>
      <button class="mt-4 mx-auto flex items-center gap-1 text-sm text-basalt-500 hover:text-clay-400" @click="auth._clearSession(); router.push('/login')">
        <ArrowLeft class="w-3.5 h-3.5" /> Back to login
      </button>
    </AppCard>
  </div>
</template>
