<script setup>
import { ref, watch } from 'vue'
import BaseModal from './common/BaseModal.vue'
import PasswordField from './common/PasswordField.vue'
import RichTextEditor from './common/RichTextEditor.vue'
import SearchSelect from './common/SearchSelect.vue'
import { passwordsApi } from '../api/services'

const props = defineProps({
  open: { type: Boolean, required: true },
  sourceId: { type: Number, default: null },
  clientId: { type: Number, default: null },
  sources: { type: Array, default: () => [] },
  clients: { type: Array, default: () => [] },
})

const emit = defineEmits(['close', 'saved'])

const selectedSourceId = ref(null)
const selectedClientId = ref(null)
const login = ref('')
const password = ref('')
const comment = ref('')
const saving = ref(false)
const error = ref('')

watch(
  () => props.open,
  (val) => {
    if (!val) return
    selectedSourceId.value = props.sourceId ?? null
    selectedClientId.value = props.clientId ?? null
    login.value = ''
    password.value = ''
    comment.value = ''
    error.value = ''
  }
)

async function submit() {
  if (!selectedSourceId.value) {
    error.value = 'Оберіть джерело'
    return
  }
  if (!login.value.trim() || !password.value) {
    error.value = 'Заповніть логін і пароль'
    return
  }
  saving.value = true
  error.value = ''
  try {
    await passwordsApi.create({
      source_id: selectedSourceId.value,
      client_id: selectedClientId.value,
      login: login.value.trim(),
      password: password.value,
      comment: comment.value,
    })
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
  <BaseModal :open="open" title="Створити пароль" width="560px" @close="$emit('close')">
    <div v-if="!sourceId && sources.length" class="form-group">
      <label class="form-label">Джерело</label>
      <SearchSelect
        v-model="selectedSourceId"
        :options="sources.map((s) => ({ value: s.id, label: s.name }))"
        placeholder="Оберіть джерело"
      />
    </div>

    <div v-if="!clientId && clients.length" class="form-group">
      <label class="form-label">Клієнт (необов'язково)</label>
      <SearchSelect
        v-model="selectedClientId"
        :options="clients.map((c) => ({ value: c.id, label: c.full_name }))"
        placeholder="Без прив'язки до клієнта"
      />
    </div>

    <div class="form-group">
      <label class="form-label">Логін</label>
      <input v-model="login" type="text" class="input" placeholder="Введіть логін" />
    </div>

    <div class="form-group">
      <label class="form-label">Пароль</label>
      <PasswordField v-model="password" />
    </div>

    <div class="form-group">
      <label class="form-label">Коментар</label>
      <RichTextEditor v-model="comment" />
    </div>

    <p v-if="error" class="error-text">{{ error }}</p>

    <template #footer>
      <button type="button" class="btn" @click="$emit('close')">Скасувати</button>
      <button type="button" class="btn btn-primary" :disabled="saving" @click="submit">
        Створити
      </button>
    </template>
  </BaseModal>
</template>
