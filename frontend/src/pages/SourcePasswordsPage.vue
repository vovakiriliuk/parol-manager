<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import StatDashboard from '../components/common/StatDashboard.vue'
import SearchSelect from '../components/common/SearchSelect.vue'
import InlineEditable from '../components/common/InlineEditable.vue'
import ConfirmModal from '../components/common/ConfirmModal.vue'
import CreatePasswordModal from '../components/CreatePasswordModal.vue'
import PasswordUsersModal from '../components/sources/PasswordUsersModal.vue'
import { clientsApi, passwordsApi, sourcesApi, usersApi } from '../api/services'
import { useAuthStore } from '../stores/auth'
import { routes } from '../router/routes'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const sourceId = computed(() => Number(route.params.id))
const sourceName = ref('Джерело')
const search = ref('')
const selectedUserId = ref(null)
const passwords = ref([])
const userOptions = ref([])
const clients = ref([])
const totalPasswords = ref(0)
const totalUsersWithAccess = ref(0)
const loading = ref(false)

const createModalOpen = ref(false)
const usersModalPwdId = ref(null)
const deleteTarget = ref(null)

const stats = computed(() => [
  { label: 'Кількість паролів', value: totalPasswords.value, icon: 'fa-solid fa-key' },
  {
    label: 'Кількість користувачів з доступом',
    value: totalUsersWithAccess.value,
    icon: 'fa-solid fa-users',
  },
])

async function loadPasswords() {
  loading.value = true
  try {
    const res = await sourcesApi.passwords(sourceId.value, {
      search: search.value,
      user_id: selectedUserId.value,
    })
    passwords.value = res.items
    totalPasswords.value = res.total_passwords
    totalUsersWithAccess.value = res.total_users_with_access
    if (res.items.length) {
      sourceName.value = res.items[0].source_name
    }
  } finally {
    loading.value = false
  }
}

async function loadMeta() {
  const [srcRes, cliRes] = await Promise.all([sourcesApi.list(), clientsApi.list()])
  const found = srcRes.items.find((s) => s.id === sourceId.value)
  if (found) sourceName.value = found.name
  clients.value = cliRes.items

  if (authStore.isAdmin) {
    const uRes = await usersApi.list()
    userOptions.value = uRes.items.map((u) => ({ value: u.id, label: u.full_name }))
  }
}

function resetFilters() {
  search.value = ''
  selectedUserId.value = null
}

async function updateField(pwdId, field, value) {
  await passwordsApi.update(pwdId, { [field]: value })
  await loadPasswords()
}

async function confirmDelete() {
  if (!deleteTarget.value) return
  await passwordsApi.remove(deleteTarget.value.id)
  deleteTarget.value = null
  await loadPasswords()
}

watch([search, selectedUserId], loadPasswords)

onMounted(() => {
  loadMeta()
  loadPasswords()
})
</script>

<template>
  <div>
    <div class="page-header">
      <div class="header-left">
        <button type="button" class="btn btn-sm" @click="router.push(routes.HOME)">
          <i class="fa-solid fa-arrow-left"></i>
          <span>Назад</span>
        </button>
        <h1 class="page-title">{{ sourceName }}</h1>
      </div>
    </div>

    <StatDashboard :items="stats" />

    <div class="card filters-bar">
      <div class="search-box">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input v-model="search" type="text" class="input" placeholder="Поиск по всем полям..." />
      </div>

      <SearchSelect
        v-if="authStore.isAdmin"
        v-model="selectedUserId"
        :options="userOptions"
        placeholder="Усі користувачі"
      />

      <button type="button" class="btn" @click="resetFilters">
        <i class="fa-solid fa-rotate-left"></i>
        <span>Скинути фільтр</span>
      </button>

      <button
        v-if="authStore.isAdmin"
        type="button"
        class="btn btn-primary"
        @click="createModalOpen = true"
      >
        <i class="fa-solid fa-plus"></i>
        <span>Додати пароль</span>
      </button>
    </div>

    <div class="card table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Логін</th>
            <th>Пароль</th>
            <th>Користувачів з доступом</th>
            <th v-if="authStore.isAdmin" style="text-align: right">Дії</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td :colspan="authStore.isAdmin ? 4 : 3" class="empty-state">Завантаження...</td>
          </tr>
          <tr v-else-if="!passwords.length">
            <td :colspan="authStore.isAdmin ? 4 : 3" class="empty-state">Паролі не знайдено</td>
          </tr>
          <tr v-for="pwd in passwords" :key="pwd.id">
            <td>
              <InlineEditable
                :model-value="pwd.login"
                :editable="authStore.isAdmin"
                @save="(val) => updateField(pwd.id, 'login', val)"
              />
            </td>
            <td>
              <InlineEditable
                :model-value="pwd.password"
                type="password"
                :editable="authStore.isAdmin"
                @save="(val) => updateField(pwd.id, 'password', val)"
              />
            </td>
            <td>{{ pwd.users_count }}</td>
            <td v-if="authStore.isAdmin" class="actions-cell">
              <button
                type="button"
                class="btn btn-sm"
                @click="usersModalPwdId = pwd.id"
              >
                <i class="fa-solid fa-user-plus"></i>
                <span>Додати користувача</span>
              </button>
              <button
                type="button"
                class="btn btn-sm btn-danger btn-icon"
                title="Видалити"
                @click="deleteTarget = pwd"
              >
                <i class="fa-solid fa-trash"></i>
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <CreatePasswordModal
      :open="createModalOpen"
      :source-id="sourceId"
      :clients="clients"
      @close="createModalOpen = false"
      @saved="loadPasswords"
    />

    <PasswordUsersModal
      :open="Boolean(usersModalPwdId)"
      :password-id="usersModalPwdId"
      @close="usersModalPwdId = null"
      @updated="loadPasswords"
    />

    <ConfirmModal
      :open="Boolean(deleteTarget)"
      title="Видалення пароля"
      :message="`Видалити пароль для «${deleteTarget?.login}»?`"
      confirm-text="Видалити"
      danger
      @confirm="confirmDelete"
      @cancel="deleteTarget = null"
    />
  </div>
</template>

<style scoped>
.header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.actions-cell {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
