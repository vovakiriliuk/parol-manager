<script setup>
import { ref, watch } from 'vue'
import BaseModal from './common/BaseModal.vue'
import ConfirmModal from './common/ConfirmModal.vue'
import { sourcesApi } from '../api/services'

const props = defineProps({
  open: { type: Boolean, required: true },
  source: { type: Object, default: null },
})

const emit = defineEmits(['close', 'saved'])

const name = ref('')
const saving = ref(false)
const error = ref('')
const confirmOpen = ref(false)

watch(
  () => [props.open, props.source],
  () => {
    name.value = props.source?.name || ''
    error.value = ''
  },
  { immediate: true }
)

function submit() {
  if (!name.value.trim()) {
    error.value = 'Введіть назву джерела'
    return
  }
  if (props.source) {
    confirmOpen.value = true
  } else {
    performSave()
  }
}

async function performSave() {
  confirmOpen.value = false
  saving.value = true
  error.value = ''
  try {
    if (props.source) {
      await sourcesApi.update(props.source.id, { name: name.value.trim() })
    } else {
      await sourcesApi.create({ name: name.value.trim() })
    }
    emit('saved')
    emit('close')
  } catch (e) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <BaseModal
    :open="open"
    :title="source ? 'Редагувати джерело' : 'Створити джерело'"
    width="440px"
    @close="$emit('close')"
  >
    <div class="logo-preview">
      <div class="letter-avatar preview-avatar">
        {{ name.trim().charAt(0) || '?' }}
      </div>
      <span class="preview-hint">Іконка формується з першої літери назви</span>
    </div>

    <div class="form-group">
      <label class="form-label">Назва джерела</label>
      <input
        v-model="name"
        type="text"
        class="input"
        placeholder="Наприклад, GitHub"
        @keyup.enter="submit"
      />
    </div>

    <p v-if="error" class="error-text">{{ error }}</p>

    <template #footer>
      <button type="button" class="btn" @click="$emit('close')">Скасувати</button>
      <button type="button" class="btn btn-primary" :disabled="saving" @click="submit">
        {{ source ? 'Зберегти' : 'Створити' }}
      </button>
    </template>

    <ConfirmModal
      :open="confirmOpen"
      title="Підтвердження зміни"
      message="Зберегти зміни джерела?"
      confirm-text="Зберегти"
      @confirm="performSave"
      @cancel="confirmOpen = false"
    />
  </BaseModal>
</template>

<style scoped>
.logo-preview {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.preview-avatar {
  width: 44px;
  height: 44px;
  font-size: 18px;
}

.preview-hint {
  font-size: 13px;
  color: var(--text-muted);
}
</style>
