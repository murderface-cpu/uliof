<script setup>
defineProps({
  hoverable: { type: Boolean, default: false },
  padding: { type: String, default: 'md' }, // none|sm|md|lg
  as: { type: String, default: 'div' },
})
</script>

<template>
  <component
    :is="as"
    :class="[
      'card',
      hoverable ? 'card-hoverable' : '',
      padding === 'none' ? '' : padding === 'sm' ? 'p-3' : padding === 'lg' ? 'p-8' : 'p-5',
    ]"
  >
    <slot />
  </component>
</template>
