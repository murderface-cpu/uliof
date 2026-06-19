<script setup>
defineProps({
  lines: { type: Number, default: 3 },
  type: { type: String, default: 'text' }, // text|circle|block
})
</script>

<template>
  <div class="animate-pulse space-y-2">
    <div
      v-for="i in lines"
      :key="i"
      :class="[
        'bg-basalt-50',
        type === 'circle' ? 'rounded-full w-10 h-10' : type === 'block' ? 'h-20 w-full rounded' : 'h-3 w-full rounded',
      ]"
    />
  </div>
</template>
