<script setup>
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '@/stores/auth'
import { authService } from '@/services/authService'
import { useUiStore } from '@/stores/ui'
import { Mail, ArrowLeft, CheckCircle2 } from 'lucide-vue-next'
import { RouterLink } from 'vue-router'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppButton from '@/components/base/AppButton.vue'

const { t } = useI18n()
const ui = useUiStore()
const email = ref('')
const sent = ref(false)
const submitting = ref(false)

const submit = async () => {
  submitting.value = true
  try {
    await authService.requestPasswordReset(email.value)
    sent.value = true
  } catch {
    ui.error('Something went wrong.')
  } finally { submitting.value = false }
}
</script>

<template>
  <div class="min-h-[70vh] flex items-center justify-center py-12 px-4">
    <AppCard padding="lg" class="w-full max-w-md">
      <div v-if="!sent">
        <h1 class="font-display text-2xl text-clay-800 font-bold mb-2">{{ t('auth.passwordResetTitle') }}</h1>
        <p class="text-sm text-basalt-500 mb-4">Enter your email and we'll send a reset link.</p>
        <form @submit.prevent="submit" class="space-y-3">
          <AppInput v-model="email" type="email" label="Email" required />
          <AppButton type="submit" :loading="submitting" block>{{ t('common.submit') }}</AppButton>
        </form>
        <RouterLink to="/login" class="mt-4 inline-flex items-center gap-1 text-sm text-clay-400">
          <ArrowLeft class="w-3.5 h-3.5" /> Back to login
        </RouterLink>
      </div>
      <div v-else class="text-center">
        <CheckCircle2 class="w-12 h-12 mx-auto text-teal-400 mb-3" />
        <p class="text-sm text-basalt-700">{{ t('auth.passwordResetSent') }}</p>
        <RouterLink to="/login" class="mt-4 inline-block text-clay-400 text-sm">Back to login</RouterLink>
      </div>
    </AppCard>
  </div>
</template>
