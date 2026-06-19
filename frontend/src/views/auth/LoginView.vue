<script setup>
import { ref } from 'vue'
import { useRouter, useRoute, RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { Mail, Lock, LogIn, ShieldOff } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppButton from '@/components/base/AppButton.vue'

const { t } = useI18n()
const auth = useAuthStore()
const ui = useUiStore()
const router = useRouter()
const route = useRoute()

const form = ref({ email: '', password: '' })
const submitting = ref(false)

const submit = async () => {
  submitting.value = true
  try {
    const res = await auth.login(form.value)
    if (res.mfaRequired) {
      router.push({ name: 'mfa' })
    } else {
      ui.success('Signed in.')
      router.push(route.query.next || { name: 'dashboard' })
    }
  } catch (err) {
    ui.error(err.response?.data?.message || 'Login failed.')
  } finally { submitting.value = false }
}
</script>

<template>
  <div class="min-h-[70vh] flex items-center justify-center py-12 px-4">
    <AppCard padding="lg" class="w-full max-w-md">
      <div class="text-center mb-6">
        <div class="w-12 h-12 mx-auto rounded-full bg-clay-50 text-clay-400 flex items-center justify-center mb-3">
          <LogIn class="w-6 h-6" />
        </div>
        <h1 class="font-display text-2xl text-clay-800 font-bold">{{ t('auth.loginTitle') }}</h1>
        <p class="text-sm text-basalt-500 mt-1">{{ t('auth.loginSubtitle') }}</p>
      </div>
      <form @submit.prevent="submit" class="space-y-3">
        <AppInput v-model="form.email" type="email" :label="t('auth.email')" required>
          <Mail class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-basalt-500" />
        </AppInput>
        <AppInput v-model="form.password" type="password" :label="t('auth.password')" required>
          <Lock class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-basalt-500" />
        </AppInput>
        <div class="flex items-center justify-between text-sm">
          <RouterLink to="/password-reset" class="text-clay-400 hover:text-clay-600">{{ t('auth.forgotPassword') }}</RouterLink>
        </div>
        <AppButton type="submit" :loading="submitting" block size="lg">
          <LogIn class="w-4 h-4" /> {{ t('auth.signIn') }}
        </AppButton>
      </form>
      <div class="my-4 flex items-center gap-3 text-xs text-basalt-500">
        <div class="flex-1 h-px bg-basalt-50"></div>
        <span>{{ t('auth.orAnonymous') }}</span>
        <div class="flex-1 h-px bg-basalt-50"></div>
      </div>
      <RouterLink to="/get-help/report-safely" class="btn btn-outline w-full">
        <ShieldOff class="w-4 h-4" /> {{ t('auth.anonymous') }}
      </RouterLink>
      <p class="text-center text-sm text-basalt-500 mt-5">
        {{ t('auth.noAccount') }}
        <RouterLink to="/register" class="text-clay-400 font-medium">{{ t('auth.createOne') }}</RouterLink>
      </p>
    </AppCard>
  </div>
</template>
