<script setup>
import { computed } from 'vue'
defineProps({
  modelValue: { type: [String, Number], default: '' },
  label: { type: String, default: '' },
  type: { type: String, default: 'text' },
  placeholder: { type: String, default: '' },
  error: { type: String, default: '' },
  hint: { type: String, default: '' },
  required: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
  id: { type: String, default: null },
})
defineEmits(['update:modelValue'])
const fieldId = computed(() => `field-${Math.random().toString(36).slice(2, 9)}`)
</script>

<template>
  <div>
    <label v-if="label" :for="id || fieldId" class="label">
      {{ label }}<span v-if="required" class="text-red-500">*</span>
    </label>
    <input
      :id="id || fieldId"
      :type="type"
      :value="modelValue"
      :placeholder="placeholder"
      :disabled="disabled"
      :class="['field', error ? 'field-error' : '']"
      @input="$emit('update:modelValue', $event.target.value)"
    />
    <p v-if="error" class="mt-1 text-xs text-red-600">{{ error }}</p>
    <p v-else-if="hint" class="mt-1 text-xs text-basalt-500">{{ hint }}</p>
  </div>
</template>
