<script setup>
import { computed, ref, watch } from 'vue'
import BaseModal from '../common/BaseModal.vue'
import SearchSelect from '../common/SearchSelect.vue'
import { passwordsApi, usersApi } from '../../api/services'

const props = defineProps({
  open: { type: Boolean, required: true },
  passwordId: { type: Number, default: null },
})

const emit = defineEmits(['close', 'updated'])

const search = ref('')
const accessUsers = ref([])
const allUsers = ref([])
const selectedUserId = ref(null)
const adding = ref(false)
const loading = ref(false)

async function loadAccesses() {
  if (!props.passwordId) return
  loading.value = true
  try {
    const [accRes, usersRes] = await Promise.all([
      passwordsApi.accesses(props.passwordId, { search: search.value }),
      usersApi.list(),
    ])
    accessUsers.value = accRes
    allUsers.value = usersRes.items
  } finally {
    loading.value = false
  }
}

watch(
  () => [props.open, props.passwordId],
  ([isOpen]) => {
    if (isOpen) {
      search.value = ''
      selectedUserId.value = null
      loadAccesses()
    }
  }
)

watch(search, () => {
  if (props.open) loadAccesses()
})

const availableUserOptions = computed(() => {
  const existingIds = new Set(accessUsers.value.map((u) => u.user_id))
  return allUsers.value
    .filter((u) => !existingIds.has(u.id))
    .map((u) => ({ value: u.id, label: `${u.full_name} (${u.login})` }))
})

async function addUser() {
  if (!selectedUserId.value || !props.passwordId) return
  adding.value = true
  try {
    await passwordsApi.grantAccess(props.passwordId, selectedUserId.value)
    selectedUserId.value = null
    await loadAccesses()
    emit('updated')
  } finally {
    adding.value = false
  }
}

async function revokeUser(userId) {
  if (!props.passwordId) return
  await passwordsApi.revokeAccess(props.passwordId, userId)
  await loadAccesses()
  emit('updated')
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString('uk-UA')
}
</script>

<template>
  <BaseModal
    :open="open"
    title="Користувачі з доступом"
    width="680px"
    @close="$emit('close')"
  >
    <div class="filters-bar card">
      <div class="search-box">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input v-model="search" type="text" class="input" placeholder="Пошук по користувачах..." />
      </div>
      <SearchSelect
        v-model="selectedUserId"
        :options="availableUserOptions"
        placeholder="Оберіть користувача"
      />
      <button
        type="button"
        class="btn btn-primary"
        :disabled="!selectedUserId || adding"
        @click="addUser"
      >
        <i class="fa-solid fa-user-plus"></i>
        <span>Додати користувача</span>
      </button>
    </div>

    <div class="card table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>ПІБ користувача</th>
            <th>Дата додавання</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="3" class="empty-state">Завантаження...</td>
          </tr>
          <tr v-else-if="!accessUsers.length">
            <td colspan="3" class="empty-state">Немає користувачів з прямим доступом</td>
          </tr>
          <tr v-for="u in accessUsers" :key="u.user_id">
            <td>{{ u.full_name }}</td>
            <td>{{ formatDate(u.created_at) }}</td>
            <td style="text-align: right">
              <button
                type="button"
                class="btn btn-sm btn-danger"
                @click="revokeUser(u.user_id)"
              >
                <i class="fa-solid fa-trash"></i>
                <span>Видалити доступ</span>
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </BaseModal>
</template>
