<script setup>
import { RouterLink } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { Users, FileText, Calendar, Server } from 'lucide-vue-next'
import AppCard from '@/components/base/AppCard.vue'

const { t } = useI18n()
</script>

<template>
  <div class="container-page py-8">
    <h1 class="section-heading mb-6">Admin Panel</h1>
    <div class="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
      <RouterLink :to="{ name: 'admin.users' }" class="card card-hoverable p-5">
        <Users class="w-7 h-7 text-clay-400 mb-2" />
        <h2 class="font-display text-clay-800 font-bold">Users</h2>
        <p class="text-xs text-basalt-500 mt-1">Manage accounts and roles</p>
      </RouterLink>
      <RouterLink :to="{ name: 'admin.content' }" class="card card-hoverable p-5">
        <FileText class="w-7 h-7 text-clay-400 mb-2" />
        <h2 class="font-display text-clay-800 font-bold">Content</h2>
        <p class="text-xs text-basalt-500 mt-1">Resource articles, pages, hero</p>
      </RouterLink>
      <RouterLink :to="{ name: 'admin.events' }" class="card card-hoverable p-5">
        <Calendar class="w-7 h-7 text-clay-400 mb-2" />
        <h2 class="font-display text-clay-800 font-bold">Events</h2>
        <p class="text-xs text-basalt-500 mt-1">Manage trainings and clinics</p>
      </RouterLink>
      <AppCard class="opacity-60">
        <Server class="w-7 h-7 text-basalt-500 mb-2" />
        <h2 class="font-display text-basalt-700 font-bold">System Health</h2>
        <p class="text-xs text-basalt-500 mt-1">Celery · Redis · Postgres</p>
      </AppCard>
    </div>
  </div>
</template>
