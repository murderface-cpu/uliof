<script setup>
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { Mail, Phone, MapPin, Send } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'
import AppInput from '@/components/base/AppInput.vue'
import AppTextarea from '@/components/base/AppTextarea.vue'
import AppButton from '@/components/base/AppButton.vue'
import { useUiStore } from '@/stores/ui'

const { t } = useI18n()
const ui = useUiStore()
const form = ref({ name: '', email: '', subject: '', message: '' })
const sending = ref(false)

const submit = async () => {
  sending.value = true
  // Stub: in production this would post to /api/v1/contact/ or a similar endpoint
  await new Promise((r) => setTimeout(r, 500))
  ui.success('Message received. We will respond within 2 business days.')
  form.value = { name: '', email: '', subject: '', message: '' }
  sending.value = false
}
</script>

<template>
  <div class="container-page py-12">
    <h1 class="section-heading mb-2">{{ $t('nav.contact') }}</h1>
    <p class="muted mb-8 max-w-2xl">
      For non-urgent enquiries, partnerships, or media, reach out below. For confidential case support, please use
      <router-link to="/get-help" class="font-medium">Get Help</router-link> or
      <router-link to="/get-help/report-safely" class="font-medium">Report Safely</router-link>.
    </p>
    <div class="grid md:grid-cols-2 gap-8">
      <AppCard padding="md">
        <h2 class="font-display text-xl text-clay-800 font-bold mb-4">Send us a message</h2>
        <form @submit.prevent="submit" class="space-y-3">
          <AppInput v-model="form.name" label="Your name" required />
          <AppInput v-model="form.email" type="email" label="Email" required />
          <AppInput v-model="form.subject" label="Subject" required />
          <AppTextarea v-model="form.message" label="Message" :rows="5" required />
          <AppButton type="submit" :loading="sending" block>
            <Send class="w-4 h-4" /> Send
          </AppButton>
        </form>
      </AppCard>
      <div class="space-y-3">
        <AppCard padding="md">
          <h2 class="font-display text-xl text-clay-800 font-bold mb-3">Reach us</h2>
          <div class="space-y-2 text-sm text-basalt-700">
            <p class="flex items-center gap-2"><Mail class="w-4 h-4 text-basalt-500" /> info@hakiyetu.org</p>
            <p class="flex items-center gap-2"><Phone class="w-4 h-4 text-basalt-500" /> +254 700 000 000</p>
            <p class="flex items-start gap-2"><MapPin class="w-4 h-4 text-basalt-500 mt-0.5" /> Haki Yetu Office, Kaptembwo, Nakuru, Kenya</p>
          </div>
        </AppCard>
        <AppCard padding="md" class="bg-amber-50 border-amber-300">
          <p class="text-sm text-amber-800">
            <strong>Not for emergencies.</strong> If you or someone you know is in danger, please call
            <a href="tel:1195" class="font-semibold underline">1195</a> or visit our
            <router-link to="/emergency" class="font-semibold underline">Emergency page</router-link>.
          </p>
        </AppCard>
      </div>
    </div>
  </div>
</template>
