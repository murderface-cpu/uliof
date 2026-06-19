<script setup>
defineProps({
  modelValue: { type: [String, Number, null], default: '' },
  options: { type: Array, required: true }, // [{ value, label }]
  label: { type: String, default: '' },
  placeholder: { type: String, default: 'Select…' },
  error: { type: String, default: '' },
  required: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
})
defineEmits(['update:modelValue'])
</script>

<template>
  <div>
    <label v-if="label" class="label">{{ label }}<span v-if="required" class="text-red-500">*</span></label>
    <select
      :value="modelValue"
      :disabled="disabled"
      :class="['field', error ? 'field-error' : '']"
      @change="$emit('update:modelValue', $event.target.value)"
    >
      <option value="" disabled>{{ placeholder }}</option>
      <option v-for="o in options" :key="o.value" :value="o.value">{{ o.label }}</option>
    </select>
    <p v-if="error" class="mt-1 text-xs text-red-600">{{ error }}</p>
  </div>
</template>
