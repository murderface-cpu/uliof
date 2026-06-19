<script setup>
import { RouterView } from 'vue-router'
import TheNavbar from '@/components/layout/TheNavbar.vue'
import TheFooter from '@/components/layout/TheFooter.vue'
import AppToast from '@/components/base/AppToast.vue'
import QuickExitBtn from '@/components/shared/QuickExitBtn.vue'
import { onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useCmsStore } from '@/stores/resources'

const auth = useAuthStore()
const cms = useCmsStore()

onMounted(async () => {
  if (auth.accessToken) await auth.fetchCurrentUser()
  cms.fetchActiveHero().catch(() => {})
})
</script>

<template>
  <a href="#main" class="skip-link">Skip to main content</a>
  <QuickExitBtn />
  <TheNavbar />
  <main id="main" class="min-h-[60vh]">
    <RouterView v-slot="{ Component }">
      <transition name="page" mode="out-in">
        <component :is="Component" />
      </transition>
    </RouterView>
  </main>
  <TheFooter />
  <AppToast />
</template>

<style>
.page-enter-active, .page-leave-active { transition: opacity 0.18s ease; }
.page-enter-from, .page-leave-to { opacity: 0; }
</style>
