<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import StatDashboard from '../components/common/StatDashboard.vue'
import SearchSelect from '../components/common/SearchSelect.vue'
import UserCreateModal from '../components/users/UserCreateModal.vue'
import { STATUS_LABELS, STATUS_OPTIONS, USER_STATUS } from '../constants/statuses'
import { clientsApi, sourcesApi, usersApi } from '../api/services'

const router = useRouter()

const search = ref('')
const selectedClientId = ref(null)
const selectedSourceId = ref(null)
const selectedStatus = ref(null)
const users = ref([])
const totalUsers = ref(0)
const clientOptions = ref([])
const sourceOptions = ref([])
const loading = ref(false)
const createModalOpen = ref(false)

const stats = computed(() => [
  { label: 'Кількість користувачів', value: totalUsers.value, icon: 'fa-solid fa-users' },
])

async function loadUsers() {
  loading.value = true
  try {
    const res = await usersApi.list({
      search: search.value,
      client_id: selectedClientId.value,
      source_id: selectedSourceId.value,
      status_filter: selectedStatus.value,
    })
    users.value = res.items
    totalUsers.value = res.total_users
  } finally {
    loading.value = false
  }
}

async function loadFilterOptions() {
  const [cliRes, srcRes] = await Promise.all([clientsApi.list(), sourcesApi.list()])
  clientOptions.value = cliRes.items.map((c) => ({ value: c.id, label: c.full_name }))
  sourceOptions.value = srcRes.items.map((s) => ({ value: s.id, label: s.name }))
}

function resetFilters() {
  search.value = ''
  selectedClientId.value = null
  selectedSourceId.value = null
  selectedStatus.value = null
}

watch([search, selectedClientId, selectedSourceId, selectedStatus], loadUsers)

onMounted(() => {
  loadFilterOptions()
  loadUsers()
})
</script>

<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">Список користувачів</h1>
    </div>

    <StatDashboard :items="stats" />

    <div class="card filters-bar">
      <div class="search-box">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input v-model="search" type="text" class="input" placeholder="Пошук по всіх полях..." />
      </div>

      <SearchSelect
        v-model="selectedClientId"
        :options="clientOptions"
        placeholder="Усі клієнти"
      />

      <SearchSelect
        v-model="selectedSourceId"
        :options="sourceOptions"
        placeholder="Усі джерела"
      />

      <SearchSelect
        v-model="selectedStatus"
        :options="STATUS_OPTIONS"
        placeholder="Усі статуси"
      />

      <button type="button" class="btn" @click="resetFilters">
        <i class="fa-solid fa-rotate-left"></i>
        <span>Скинути фільтр</span>
      </button>

      <button type="button" class="btn btn-primary" @click="createModalOpen = true">
        <i class="fa-solid fa-user-plus"></i>
        <span>Додати користувача</span>
      </button>
    </div>

    <div class="card table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Користувач</th>
            <th>Телефон</th>
            <th>Клієнтів</th>
            <th>Джерел</th>
            <th>Паролів</th>
            <th>Статус</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="6" class="empty-state">Завантаження...</td>
          </tr>
          <tr v-else-if="!users.length">
            <td colspan="6" class="empty-state">Користувачів не знайдено</td>
          </tr>
          <tr
            v-for="u in users"
            :key="u.id"
            class="clickable"
            @click="router.push(`/users/${u.id}`)"
          >
            <td>
              <div class="user-cell">
                <div class="letter-avatar round">{{ u.full_name.charAt(0) }}</div>
                <span>{{ u.full_name }}</span>
              </div>
            </td>
            <td>{{ u.phone }}</td>
            <td>{{ u.clients_count }}</td>
            <td>{{ u.sources_count }}</td>
            <td>{{ u.passwords_count }}</td>
            <td>
              <span
                class="badge"
                :class="u.status === USER_STATUS.ACTIVE ? 'badge-success' : 'badge-muted'"
              >
                {{ STATUS_LABELS[u.status] }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <UserCreateModal
      :open="createModalOpen"
      @close="createModalOpen = false"
      @saved="loadUsers"
    />
  </div>
</template>

<style scoped>
.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 500;
}
</style>
