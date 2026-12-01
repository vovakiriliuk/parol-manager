<script setup>
import { ref } from 'vue'
import { passwordsApi } from '../../api/services'

const props = defineProps({
  modelValue: { type: String, default: '' },
  placeholder: { type: String, default: 'Введіть пароль' },
  allowGenerate: { type: Boolean, default: true },
})

const emit = defineEmits(['update:modelValue'])

const visible = ref(false)
const generating = ref(false)

async function generate() {
  generating.value = true
  try {
    const res = await passwordsApi.generate()
    emit('update:modelValue', res.password)
    visible.value = true
  } finally {
    generating.value = false
  }
}

async function copyValue() {
  if (!props.modelValue) return
  await navigator.clipboard.writeText(props.modelValue)
}
</script>

<template>
  <div class="password-field">
    <div class="input-wrap">
      <input
        :type="visible ? 'text' : 'password'"
        class="input"
        :value="modelValue"
        :placeholder="placeholder"
        @input="$emit('update:modelValue', $event.target.value)"
      />
      <button
        type="button"
        class="icon-btn"
        title="Показати / приховати"
        @click="visible = !visible"
      >
        <i :class="visible ? 'fa-solid fa-eye-slash' : 'fa-solid fa-eye'"></i>
      </button>
      <button
        v-if="modelValue"
        type="button"
        class="icon-btn"
        title="Копіювати"
        @click="copyValue"
      >
        <i class="fa-regular fa-copy"></i>
      </button>
    </div>
    <button
      v-if="allowGenerate"
      type="button"
      class="btn btn-sm"
      :disabled="generating"
      @click="generate"
    >
      <i class="fa-solid fa-wand-magic-sparkles"></i>
      <span>Згенерувати пароль</span>
    </button>
  </div>
</template>

<style scoped>
.password-field {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.input-wrap {
  position: relative;
  flex: 1 1 200px;
  display: flex;
  align-items: center;
}

.input-wrap .input {
  padding-right: 64px;
}

.icon-btn {
  position: absolute;
  right: 8px;
  border: none;
  background: transparent;
  color: var(--text-muted);
  padding: 4px;
}

.icon-btn:nth-of-type(2) {
  right: 32px;
}

.icon-btn:hover {
  color: var(--text);
}
</style>
