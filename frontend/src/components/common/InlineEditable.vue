<script setup>
import { ref, watch } from 'vue'
import { passwordsApi } from '../../api/services'
import ConfirmModal from './ConfirmModal.vue'

const props = defineProps({
  modelValue: { type: String, default: '' },
  type: { type: String, default: 'text' },
  editable: { type: Boolean, default: false },
})

const emit = defineEmits(['save'])

const editing = ref(false)
const draft = ref(props.modelValue)
const revealed = ref(false)
const confirmOpen = ref(false)
const copied = ref(false)

watch(
  () => props.modelValue,
  (val) => {
    if (!editing.value) draft.value = val
  }
)

function startEdit() {
  if (!props.editable) return
  draft.value = props.modelValue
  editing.value = true
}

function cancelEdit() {
  editing.value = false
  draft.value = props.modelValue
}

function requestSave() {
  if (draft.value === props.modelValue) {
    editing.value = false
    return
  }
  confirmOpen.value = true
}

function confirmSave() {
  confirmOpen.value = false
  editing.value = false
  emit('save', draft.value)
}

async function generateDraft() {
  const res = await passwordsApi.generate()
  draft.value = res.password
  revealed.value = true
}

async function copyText() {
  if (!props.modelValue) return
  await navigator.clipboard.writeText(props.modelValue)
  copied.value = true
  setTimeout(() => {
    copied.value = false
  }, 1200)
}
</script>

<template>
  <div class="inline-field">
    <template v-if="editing">
      <input
        v-model="draft"
        :type="type === 'password' && !revealed ? 'password' : 'text'"
        class="input input-inline"
        @keyup.enter="requestSave"
        @keyup.esc="cancelEdit"
      />
      <button
        v-if="type === 'password'"
        type="button"
        class="btn btn-sm btn-icon"
        title="Згенерувати пароль"
        @click="generateDraft"
      >
        <i class="fa-solid fa-wand-magic-sparkles"></i>
      </button>
      <button type="button" class="btn btn-sm btn-primary" @click="requestSave">
        <i class="fa-solid fa-check"></i>
      </button>
      <button type="button" class="btn btn-sm" @click="cancelEdit">
        <i class="fa-solid fa-xmark"></i>
      </button>
    </template>

    <template v-else>
      <span class="value-text">
        {{ type === 'password' && !revealed ? '••••••••••••' : modelValue }}
      </span>
      <button
        v-if="type === 'password'"
        type="button"
        class="inline-icon"
        title="Показати / приховати"
        @click="revealed = !revealed"
      >
        <i :class="revealed ? 'fa-solid fa-eye-slash' : 'fa-solid fa-eye'"></i>
      </button>
      <button
        type="button"
        class="inline-icon"
        :title="copied ? 'Скопійовано' : 'Копіювати'"
        @click="copyText"
      >
        <i :class="copied ? 'fa-solid fa-check' : 'fa-regular fa-copy'"></i>
      </button>
      <button
        v-if="editable"
        type="button"
        class="inline-icon"
        title="Редагувати"
        @click="startEdit"
      >
        <i class="fa-solid fa-pen"></i>
      </button>
    </template>

    <ConfirmModal
      :open="confirmOpen"
      title="Підтвердження зміни"
      message="Ви впевнені, що хочете зберегти нове значення?"
      confirm-text="Зберегти"
      @confirm="confirmSave"
      @cancel="confirmOpen = false"
    />
  </div>
</template>

<style scoped>
.inline-field {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.input-inline {
  width: 170px;
  padding: 5px 8px;
}

.value-text {
  font-family: ui-monospace, Consolas, monospace;
  font-size: 13px;
}

.inline-icon {
  border: none;
  background: transparent;
  color: var(--text-muted);
  padding: 3px 4px;
}

.inline-icon:hover {
  color: var(--primary);
}
</style>
