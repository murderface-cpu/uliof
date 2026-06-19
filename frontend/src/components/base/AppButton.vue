<script setup>
import { computed } from 'vue'
import { Loader2 } from 'lucide-vue-next'

const props = defineProps({
  variant: { type: String, default: 'primary' }, // primary|outline|teal|ghost|danger
  size: { type: String, default: 'md' }, // sm|md|lg
  loading: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
  type: { type: String, default: 'button' },
  block: { type: Boolean, default: false },
  to: { type: [String, Object], default: null },
  href: { type: String, default: null },
  as: { type: String, default: 'button' }, // button|a|RouterLink
})

const classes = computed(() => {
  const variants = {
    primary: 'bg-clay-400 text-ivory-100 hover:bg-clay-500 disabled:bg-clay-200',
    teal: 'bg-teal-400 text-ivory-100 hover:bg-teal-500 disabled:bg-teal-200',
    outline: 'border border-clay-400 text-clay-400 hover:bg-clay-50 disabled:opacity-50',
    ghost: 'text-clay-800 hover:bg-basalt-50',
    danger: 'bg-red-600 text-white hover:bg-red-700',
    secondary: 'bg-basalt-100 text-basalt-900 hover:bg-basalt-200',
  }
  const sizes = { sm: 'btn-sm', md: 'btn-md', lg: 'btn-lg' }
  return ['btn', variants[props.variant] || variants.primary, sizes[props.size] || sizes.md, props.block ? 'w-full' : '']
})

const tag = computed(() => {
  if (props.as === 'a' || props.href) return 'a'
  if (props.to) return 'router-link'
  return 'button'
})
</script>

<template>
  <component
    :is="tag"
    :to="to"
    :href="href"
    :type="tag === 'button' ? type : undefined"
    :disabled="disabled || loading"
    :class="classes"
  >
    <Loader2 v-if="loading" class="w-4 h-4 animate-spin" />
    <slot v-else name="icon" />
    <slot />
  </component>
</template>
