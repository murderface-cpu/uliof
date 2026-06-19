<script setup>
import { onMounted, onUnmounted, watch, ref } from 'vue'
import { X } from 'lucide-vue-next'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  title: { type: String, default: '' },
  size: { type: String, default: 'md' }, // sm|md|lg|xl
  closeable: { type: Boolean, default: true },
})
const emit = defineEmits(['update:modelValue', 'close'])

const dialogRef = ref(null)

watch(() => props.modelValue, (open) => {
  if (open) {
    document.body.style.overflow = 'hidden'
    setTimeout(() => dialogRef.value?.focus(), 50)
  } else {
    document.body.style.overflow = ''
  }
})

const onKeydown = (e) => { if (e.key === 'Escape' && props.modelValue && props.closeable) emit('update:modelValue', false) }
onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown)
  document.body.style.overflow = ''
})

const sizeClass = { sm: 'max-w-sm', md: 'max-w-md', lg: 'max-w-2xl', xl: 'max-w-4xl' }
</script>

<template>
  <Teleport to="body">
    <div
      v-if="modelValue"
      class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-basalt-900/50"
      role="dialog"
      aria-modal="true"
      :aria-label="title"
      @click.self="closeable && emit('update:modelValue', false)"
    >
      <div
        ref="dialogRef"
        tabindex="-1"
        :class="['relative w-full bg-white rounded shadow-xl outline-none animate-fade-in-up', sizeClass[size] || sizeClass.md]"
      >
        <header v-if="title || closeable" class="flex items-center justify-between px-5 py-3 border-b border-basalt-50">
          <h3 class="text-lg font-semibold font-display text-clay-800">{{ title }}</h3>
          <button v-if="closeable" class="p-1 rounded hover:bg-basalt-50" @click="emit('update:modelValue', false)" aria-label="Close">
            <X class="w-5 h-5" />
          </button>
        </header>
        <div class="p-5">
          <slot />
        </div>
        <footer v-if="$slots.footer" class="px-5 py-3 border-t border-basalt-50 flex justify-end gap-2">
          <slot name="footer" />
        </footer>
      </div>
    </div>
  </Teleport>
</template>
