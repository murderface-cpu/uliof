<script setup>
defineProps({
  variant: { type: String, default: 'basalt' }, // clay|teal|amber|red|basalt
  size: { type: String, default: 'sm' }, // sm|md
})
</script>

<template>
  <span :class="['badge', `badge-${variant}`, size === 'md' ? 'text-sm px-2.5 py-1' : '']">
    <slot />
  </span>
</template>
