<script setup>
import { ref, watch } from 'vue'
import BaseModal from '../common/BaseModal.vue'
import PasswordField from '../common/PasswordField.vue'
import SearchSelect from '../common/SearchSelect.vue'
import { ROLE_LABELS, USER_ROLES } from '../../constants/roles'
import { STATUS_OPTIONS, USER_STATUS } from '../../constants/statuses'
import { usersApi } from '../../api/services'

const props = defineProps({
  open: { type: Boolean, required: true },
})

const emit = defineEmits(['close', 'saved'])

const fullName = ref('')
const phone = ref('')
const login = ref('')
const password = ref('')
const role = ref(USER_ROLES.USER)
const status = ref(USER_STATUS.ACTIVE)
const saving = ref(false)
const error = ref('')

const roleOptions = [
  { value: USER_ROLES.USER, label: ROLE_LABELS[USER_ROLES.USER] },
  { value: USER_ROLES.ADMIN, label: ROLE_LABELS[USER_ROLES.ADMIN] },
]

watch(
  () => props.open,
  (val) => {
    if (!val) return
    fullName.value = ''
    phone.value = ''
    login.value = ''
    password.value = ''
    role.value = USER_ROLES.USER
    status.value = USER_STATUS.ACTIVE
    error.value = ''
  }
)

async function submit() {
  if (!fullName.value.trim() || !phone.value.trim() || !login.value.trim() || !password.value) {
    error.value = 'Заповніть усі обов\'язкові поля'
    return
  }
  saving.value = true
  error.value = ''
  try {
    await usersApi.create({
      full_name: fullName.value.trim(),
      phone: phone.value.trim(),
      login: login.value.trim(),
      password: password.value,
      role: role.value,
      status: status.value,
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
  <BaseModal :open="open" title="Додати користувача" width="480px" @close="$emit('close')">
    <div class="form-group">
      <label class="form-label">ПІБ</label>
      <input v-model="fullName" type="text" class="input" placeholder="Іваненко Іван" />
    </div>

    <div class="form-group">
      <label class="form-label">Телефон</label>
      <input v-model="phone" type="text" class="input" placeholder="+380..." />
    </div>

    <div class="form-group">
      <label class="form-label">Логін</label>
      <input v-model="login" type="text" class="input" placeholder="Логін" />
    </div>

    <div class="form-group">
      <label class="form-label">Пароль</label>
      <PasswordField v-model="password" />
    </div>

    <div class="form-group">
      <label class="form-label">Роль</label>
      <SearchSelect v-model="role" :options="roleOptions" placeholder="Оберіть роль" />
    </div>

    <div class="form-group">
      <label class="form-label">Статус</label>
      <SearchSelect v-model="status" :options="STATUS_OPTIONS" placeholder="Оберіть статус" />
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
