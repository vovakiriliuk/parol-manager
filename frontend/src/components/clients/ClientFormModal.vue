<script setup>
import { ref, watch } from 'vue'
import BaseModal from '../common/BaseModal.vue'
import ConfirmModal from '../common/ConfirmModal.vue'
import { clientsApi } from '../../api/services'

const props = defineProps({
  open: { type: Boolean, required: true },
  client: { type: Object, default: null },
})

const emit = defineEmits(['close', 'saved'])

const fullName = ref('')
const phone = ref('')
const saving = ref(false)
const error = ref('')
const confirmOpen = ref(false)

watch(
  () => [props.open, props.client],
  () => {
    fullName.value = props.client?.full_name || ''
    phone.value = props.client?.phone || ''
    error.value = ''
  },
  { immediate: true }
)

function submit() {
  if (!fullName.value.trim() || !phone.value.trim()) {
    error.value = 'Заповніть ПІБ і телефон'
    return
  }
  if (props.client) {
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
    const payload = { full_name: fullName.value.trim(), phone: phone.value.trim() }
    if (props.client) {
      await clientsApi.update(props.client.id, payload)
    } else {
      await clientsApi.create(payload)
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
    :title="client ? 'Редагувати клієнта' : 'Створити клієнта'"
    width="440px"
    @close="$emit('close')"
  >
    <div class="form-group">
      <label class="form-label">ПІБ</label>
      <input v-model="fullName" type="text" class="input" placeholder="Іваненко Іван Іванович" />
    </div>

    <div class="form-group">
      <label class="form-label">Телефон</label>
      <input v-model="phone" type="text" class="input" placeholder="+380..." />
    </div>

    <p v-if="error" class="error-text">{{ error }}</p>

    <template #footer>
      <button type="button" class="btn" @click="$emit('close')">Скасувати</button>
      <button type="button" class="btn btn-primary" :disabled="saving" @click="submit">
        {{ client ? 'Зберегти' : 'Створити' }}
      </button>
    </template>

    <ConfirmModal
      :open="confirmOpen"
      title="Підтвердження зміни"
      message="Зберегти зміни клієнта?"
      confirm-text="Зберегти"
      @confirm="performSave"
      @cancel="confirmOpen = false"
    />
  </BaseModal>
</template>
