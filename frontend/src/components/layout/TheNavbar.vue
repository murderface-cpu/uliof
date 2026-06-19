<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { Menu, X, ChevronDown, LogOut, User, LayoutDashboard, Shield, Phone } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import LanguageToggle from '@/components/shared/LanguageToggle.vue'

const { t } = useI18n()
const auth = useAuthStore()
const ui = useUiStore()
const router = useRouter()

const open = ref(false)
const userMenuOpen = ref(false)
const userMenuRef = ref(null)

const close = () => { open.value = false; userMenuOpen.value = false }
const onLogout = async () => {
  await auth.logout()
  ui.success('Signed out.')
  router.push({ name: 'home' })
  close()
}

const onClickOutside = (e) => {
  if (userMenuRef.value && !userMenuRef.value.contains(e.target)) userMenuOpen.value = false
}
onMounted(() => document.addEventListener('click', onClickOutside))
onUnmounted(() => document.removeEventListener('click', onClickOutside))
</script>

<template>
  <header class="sticky top-0 z-30 bg-ivory-100/95 backdrop-blur border-b border-basalt-50">
    <div class="container-page flex items-center h-16 gap-4">
      <RouterLink :to="{ name: 'home' }" class="flex items-center gap-2 shrink-0">
        <div class="w-9 h-9 rounded bg-clay-800 text-ivory-100 flex items-center justify-center font-display font-bold text-sm">H.Y.</div>
        <span class="font-display text-lg text-clay-800 font-bold">Haki Yetu</span>
      </RouterLink>

      <nav class="hidden lg:flex items-center gap-1 flex-1 ml-4">
        <RouterLink :to="{ name: 'home' }" class="px-3 py-2 text-sm rounded hover:bg-basalt-50">{{ t('nav.home') }}</RouterLink>
        <RouterLink :to="{ name: 'get-help' }" class="px-3 py-2 text-sm rounded hover:bg-basalt-50">{{ t('nav.getHelp') }}</RouterLink>
        <RouterLink :to="{ name: 'resources' }" class="px-3 py-2 text-sm rounded hover:bg-basalt-50">{{ t('nav.resources') }}</RouterLink>
        <RouterLink :to="{ name: 'events' }" class="px-3 py-2 text-sm rounded hover:bg-basalt-50">{{ t('nav.events') }}</RouterLink>
        <RouterLink :to="{ name: 'referral-map' }" class="px-3 py-2 text-sm rounded hover:bg-basalt-50">{{ t('nav.referralMap') }}</RouterLink>
        <RouterLink :to="{ name: 'about' }" class="px-3 py-2 text-sm rounded hover:bg-basalt-50">{{ t('nav.about') }}</RouterLink>
      </nav>

      <div class="hidden md:flex items-center gap-2 ml-auto">
        <RouterLink :to="{ name: 'emergency' }" class="text-red-600 hover:text-red-700 inline-flex items-center gap-1 text-sm font-medium">
          <Phone class="w-4 h-4" /> {{ t('nav.emergency') }}
        </RouterLink>
        <LanguageToggle />
        <template v-if="auth.isAuthenticated">
          <div ref="userMenuRef" class="relative">
            <button class="btn btn-sm btn-ghost inline-flex items-center gap-1" @click.stop="userMenuOpen = !userMenuOpen">
              <User class="w-4 h-4" />
              <span class="hidden sm:inline">{{ auth.user?.full_name || auth.user?.email }}</span>
              <ChevronDown class="w-3 h-3" />
            </button>
            <div v-if="userMenuOpen" class="absolute right-0 mt-1 w-48 bg-white border border-basalt-50 rounded shadow-card-hover py-1">
              <RouterLink :to="{ name: 'dashboard' }" class="block px-3 py-1.5 text-sm hover:bg-basalt-50" @click="close">
                <LayoutDashboard class="inline w-4 h-4 mr-2" /> {{ t('nav.dashboard') }}
              </RouterLink>
              <RouterLink :to="{ name: 'dashboard.my-cases' }" class="block px-3 py-1.5 text-sm hover:bg-basalt-50" @click="close">
                <Shield class="inline w-4 h-4 mr-2" /> {{ t('nav.myCases') }}
              </RouterLink>
              <button @click="onLogout" class="w-full text-left block px-3 py-1.5 text-sm hover:bg-basalt-50 text-red-600">
                <LogOut class="inline w-4 h-4 mr-2" /> {{ t('nav.logout') }}
              </button>
            </div>
          </div>
        </template>
        <template v-else>
          <RouterLink :to="{ name: 'login' }" class="btn btn-sm btn-ghost">{{ t('nav.login') }}</RouterLink>
          <RouterLink :to="{ name: 'register' }" class="btn btn-sm btn-primary">{{ t('nav.register') }}</RouterLink>
        </template>
      </div>

      <button class="md:hidden ml-auto p-2" @click="open = !open" :aria-label="open ? 'Close menu' : 'Open menu'">
        <Menu v-if="!open" class="w-6 h-6" />
        <X v-else class="w-6 h-6" />
      </button>
    </div>

    <!-- Mobile menu -->
    <div v-if="open" class="md:hidden border-t border-basalt-50 bg-ivory-100">
      <div class="container-page py-3 space-y-1">
        <RouterLink :to="{ name: 'home' }" class="block px-3 py-2 rounded hover:bg-basalt-50" @click="close">{{ t('nav.home') }}</RouterLink>
        <RouterLink :to="{ name: 'get-help' }" class="block px-3 py-2 rounded hover:bg-basalt-50" @click="close">{{ t('nav.getHelp') }}</RouterLink>
        <RouterLink :to="{ name: 'resources' }" class="block px-3 py-2 rounded hover:bg-basalt-50" @click="close">{{ t('nav.resources') }}</RouterLink>
        <RouterLink :to="{ name: 'events' }" class="block px-3 py-2 rounded hover:bg-basalt-50" @click="close">{{ t('nav.events') }}</RouterLink>
        <RouterLink :to="{ name: 'referral-map' }" class="block px-3 py-2 rounded hover:bg-basalt-50" @click="close">{{ t('nav.referralMap') }}</RouterLink>
        <RouterLink :to="{ name: 'about' }" class="block px-3 py-2 rounded hover:bg-basalt-50" @click="close">{{ t('nav.about') }}</RouterLink>
        <RouterLink :to="{ name: 'emergency' }" class="block px-3 py-2 rounded text-red-600 hover:bg-red-50" @click="close">{{ t('nav.emergency') }}</RouterLink>
        <div class="border-t border-basalt-50 my-2"></div>
        <template v-if="auth.isAuthenticated">
          <RouterLink :to="{ name: 'dashboard' }" class="block px-3 py-2 rounded hover:bg-basalt-50" @click="close">{{ t('nav.dashboard') }}</RouterLink>
          <button @click="onLogout" class="w-full text-left block px-3 py-2 rounded text-red-600 hover:bg-red-50">{{ t('nav.logout') }}</button>
        </template>
        <template v-else>
          <RouterLink :to="{ name: 'login' }" class="block px-3 py-2 rounded hover:bg-basalt-50" @click="close">{{ t('nav.login') }}</RouterLink>
          <RouterLink :to="{ name: 'register' }" class="block px-3 py-2 rounded bg-clay-400 text-ivory-100 text-center" @click="close">{{ t('nav.register') }}</RouterLink>
        </template>
        <div class="pt-2"><LanguageToggle /></div>
      </div>
    </div>
  </header>
</template>
