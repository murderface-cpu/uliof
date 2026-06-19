<script setup>
import { RouterLink } from 'vue-router'
import AppButton from '@/components/base/AppButton.vue'
</script>

<template>
  <div class="container-narrow py-20 text-center">
    <h1 class="heading-hero text-clay-800 mb-2">404</h1>
    <p class="text-lg text-basalt-500 mb-6">The page you're looking for doesn't exist.</p>
    <RouterLink to="/">
      <AppButton variant="primary">Back to home</AppButton>
    </RouterLink>
  </div>
</template>
