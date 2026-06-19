<script setup>
import { computed } from 'vue'
import { ChevronLeft, ChevronRight } from 'lucide-vue-next'

const props = defineProps({
  meta: { type: Object, default: () => ({}) },
})
const emit = defineEmits(['change'])

const pages = computed(() => {
  const total = props.meta?.total_pages || 1
  const current = props.meta?.page || 1
  const out = []
  const push = (n) => out.push(n)
  if (total <= 7) {
    for (let i = 1; i <= total; i++) push(i)
  } else {
    push(1)
    if (current > 3) push('…')
    for (let i = Math.max(2, current - 1); i <= Math.min(total - 1, current + 1); i++) push(i)
    if (current < total - 2) push('…')
    push(total)
  }
  return out
})

const go = (p) => { if (typeof p === 'number') emit('change', p) }
</script>

<template>
  <nav v-if="meta.total_pages > 1" class="flex items-center gap-1" aria-label="Pagination">
    <button
      class="btn btn-sm btn-ghost"
      :disabled="!meta.previous"
      @click="go((meta.page || 1) - 1)"
    >
      <ChevronLeft class="w-4 h-4" /> Prev
    </button>
    <button
      v-for="(p, i) in pages"
      :key="i"
      :class="['btn btn-sm', p === meta.page ? 'bg-clay-400 text-ivory-100' : 'btn-ghost']"
      :disabled="p === '…'"
      @click="go(p)"
    >
      {{ p }}
    </button>
    <button
      class="btn btn-sm btn-ghost"
      :disabled="!meta.next"
      @click="go((meta.page || 1) + 1)"
    >
      Next <ChevronRight class="w-4 h-4" />
    </button>
  </nav>
</template>
