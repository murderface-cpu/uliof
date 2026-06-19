<script setup>
import { ref, computed } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { UserPlus, Mail, Lock, User, Phone } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppSelect from '@/components/base/AppSelect.vue'
import AppButton from '@/components/base/AppButton.vue'
import { SETTLEMENT_ZONES } from '@/utils/constants'
import { isEmail, minLength } from '@/utils/validators'

const { t } = useI18n()
const auth = useAuthStore()
const ui = useUiStore()
const router = useRouter()

const form = ref({
  email: '', password: '', password_confirm: '',
  full_name: '', phone: '',
  preferred_language: 'en',
  settlement_zone: '',
  accept_terms: false, accept_privacy: false,
})
const errors = ref({})
const submitting = ref(false)

const zoneOptions = computed(() => [
  { value: '', label: '—' },
  ...SETTLEMENT_ZONES.map((z) => ({ value: z.value, label: z.labelEn })),
])
const langOptions = [
  { value: 'en', label: 'English' },
  { value: 'sw', label: 'Kiswahili' },
]

const validate = () => {
  errors.value = {}
  if (!isEmail(form.value.email)) errors.value.email = t('errors.email')
  if (!form.value.password || form.value.password.length < 10) errors.value.password = t('errors.minLength', { n: 10 })
  if (form.value.password !== form.value.password_confirm) errors.value.password_confirm = t('errors.passwordsMatch')
  if (!form.value.accept_terms) errors.value.accept_terms = t('errors.required')
  if (!form.value.accept_privacy) errors.value.accept_privacy = t('errors.required')
  return Object.keys(errors.value).length === 0
}

const submit = async () => {
  if (!validate()) return
  submitting.value = true
  try {
    await auth.register(form.value)
    ui.success('Account created.')
    router.push({ name: 'dashboard' })
  } catch (err) {
    const fe = err.response?.data?.field_errors || {}
    errors.value = fe
    ui.error(err.response?.data?.message || 'Registration failed.')
  } finally { submitting.value = false }
}
</script>

<template>
  <div class="min-h-[70vh] flex items-center justify-center py-12 px-4">
    <AppCard padding="lg" class="w-full max-w-lg">
      <div class="text-center mb-6">
        <div class="w-12 h-12 mx-auto rounded-full bg-clay-50 text-clay-400 flex items-center justify-center mb-3">
          <UserPlus class="w-6 h-6" />
        </div>
        <h1 class="font-display text-2xl text-clay-800 font-bold">{{ t('auth.registerTitle') }}</h1>
        <p class="text-sm text-basalt-500 mt-1">{{ t('auth.registerSubtitle') }}</p>
      </div>
      <form @submit.prevent="submit" class="space-y-3">
        <div class="grid sm:grid-cols-2 gap-3">
          <AppInput v-model="form.full_name" :label="t('auth.fullName')" />
          <AppInput v-model="form.email" type="email" :label="t('auth.email')" required :error="errors.email" />
        </div>
        <div class="grid sm:grid-cols-2 gap-3">
          <AppInput v-model="form.password" type="password" :label="t('auth.password')" required :error="errors.password" />
          <AppInput v-model="form.password_confirm" type="password" :label="t('auth.passwordConfirm')" required :error="errors.password_confirm" />
        </div>
        <div class="grid sm:grid-cols-2 gap-3">
          <AppInput v-model="form.phone" :label="t('auth.phone')" />
          <AppSelect v-model="form.preferred_language" :options="langOptions" :label="t('auth.preferredLanguage')" />
        </div>
        <AppSelect v-model="form.settlement_zone" :options="zoneOptions" :label="t('auth.settlementZone')" />
        <div class="space-y-2 pt-2">
          <label class="flex items-start gap-2 text-sm">
            <input v-model="form.accept_terms" type="checkbox" class="mt-1" />
            <span>
              {{ t('auth.acceptTerms') }} ·
              <RouterLink :to="{ name: 'page', params: { slug: 'terms-of-service' } }" class="text-clay-400">Read terms</RouterLink>
            </span>
          </label>
          <p v-if="errors.accept_terms" class="text-xs text-red-600">{{ errors.accept_terms }}</p>
          <label class="flex items-start gap-2 text-sm">
            <input v-model="form.accept_privacy" type="checkbox" class="mt-1" />
            <span>
              {{ t('auth.acceptPrivacy') }} ·
              <RouterLink :to="{ name: 'page', params: { slug: 'privacy-policy' } }" class="text-clay-400">Read privacy policy</RouterLink>
            </span>
          </label>
          <p v-if="errors.accept_privacy" class="text-xs text-red-600">{{ errors.accept_privacy }}</p>
        </div>
        <AppButton type="submit" :loading="submitting" block size="lg">
          <UserPlus class="w-4 h-4" /> {{ t('auth.signUp') }}
        </AppButton>
      </form>
      <p class="text-center text-sm text-basalt-500 mt-5">
        {{ t('auth.haveAccount') }}
        <RouterLink to="/login" class="text-clay-400 font-medium">{{ t('auth.signIn') }}</RouterLink>
      </p>
    </AppCard>
  </div>
</template>
