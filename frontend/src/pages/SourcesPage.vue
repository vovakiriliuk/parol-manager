<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import StatDashboard from '../components/common/StatDashboard.vue'
import SearchSelect from '../components/common/SearchSelect.vue'
import ConfirmModal from '../components/common/ConfirmModal.vue'
import CreateSourceModal from '../components/CreateSourceModal.vue'
import CreatePasswordModal from '../components/CreatePasswordModal.vue'
import { clientsApi, sourcesApi } from '../api/services'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const search = ref('')
const selectedSourceId = ref(null)
const sources = ref([])
const allSourceOptions = ref([])
const clients = ref([])
const totalSources = ref(0)
const totalPasswords = ref(0)
const loading = ref(false)

const sourceModalOpen = ref(false)
const editingSource = ref(null)
const passwordModalOpen = ref(false)
const passwordSourceId = ref(null)
const deleteTarget = ref(null)

const stats = computed(() => [
  { label: 'Кількість паролів', value: totalPasswords.value, icon: 'fa-solid fa-key' },
  { label: 'Кількість джерел', value: totalSources.value, icon: 'fa-solid fa-layer-group' },
])

async function loadSources() {
  loading.value = true
  try {
    const res = await sourcesApi.list({
      search: search.value,
      source_id: selectedSourceId.value,
    })
    sources.value = res.items
    totalSources.value = res.total_sources
    totalPasswords.value = res.total_passwords
    if (!search.value && !selectedSourceId.value) {
      allSourceOptions.value = res.items.map((s) => ({ value: s.id, label: s.name }))
    }
  } finally {
    loading.value = false
  }
}

async function loadClients() {
  const res = await clientsApi.list()
  clients.value = res.items
}

function resetFilters() {
  search.value = ''
  selectedSourceId.value = null
}

function openCreateSource() {
  editingSource.value = null
  sourceModalOpen.value = true
}

function openEditSource(source) {
  editingSource.value = source
  sourceModalOpen.value = true
}

function openAddPassword(sourceId) {
  passwordSourceId.value = sourceId
  passwordModalOpen.value = true
}

function goToSourcePasswords(sourceId) {
  router.push(`/sources/${sourceId}`)
}

async function confirmDelete() {
  if (!deleteTarget.value) return
  await sourcesApi.remove(deleteTarget.value.id)
  deleteTarget.value = null
  await loadSources()
}

watch([search, selectedSourceId], loadSources)

onMounted(() => {
  loadSources()
  loadClients()
})
</script>

<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">Список джерел</h1>
    </div>

    <StatDashboard :items="stats" />

    <div class="card filters-bar">
      <div class="search-box">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input v-model="search" type="text" class="input" placeholder="Пошук по всіх полях..." />
      </div>

      <SearchSelect
        v-model="selectedSourceId"
        :options="allSourceOptions"
        placeholder="Усі джерела"
      />

      <button type="button" class="btn" @click="resetFilters">
        <i class="fa-solid fa-rotate-left"></i>
        <span>Скинути фільтр</span>
      </button>

      <button
        v-if="authStore.isAdmin"
        type="button"
        class="btn btn-primary"
        @click="openCreateSource"
      >
        <i class="fa-solid fa-plus"></i>
        <span>Додати джерело</span>
      </button>
    </div>

    <div class="card table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Джерело</th>
            <th>Кількість паролів</th>
            <th style="text-align: right">Дії</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="3" class="empty-state">Завантаження...</td>
          </tr>
          <tr v-else-if="!sources.length">
            <td colspan="3" class="empty-state">Джерела не знайдено</td>
          </tr>
          <tr
            v-for="src in sources"
            :key="src.id"
            class="clickable"
            @click="goToSourcePasswords(src.id)"
          >
            <td>
              <div class="source-name-cell">
                <div class="letter-avatar">{{ src.name.charAt(0) }}</div>
                <span class="source-title">{{ src.name }}</span>
              </div>
            </td>
            <td>{{ src.passwords_count }}</td>
            <td class="actions-cell" @click.stop>
              <button
                v-if="authStore.isAdmin"
                type="button"
                class="btn btn-sm"
                @click="openAddPassword(src.id)"
              >
                <i class="fa-solid fa-plus"></i>
                <span>Додати пароль</span>
              </button>
              <button
                v-if="authStore.isAdmin"
                type="button"
                class="btn btn-sm btn-icon"
                title="Редагувати джерело"
                @click="openEditSource(src)"
              >
                <i class="fa-solid fa-pen"></i>
              </button>
              <button
                v-if="authStore.isAdmin"
                type="button"
                class="btn btn-sm btn-danger btn-icon"
                title="Видалити"
                @click="deleteTarget = src"
              >
                <i class="fa-solid fa-trash"></i>
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <CreateSourceModal
      :open="sourceModalOpen"
      :source="editingSource"
      @close="sourceModalOpen = false"
      @saved="loadSources"
    />

    <CreatePasswordModal
      :open="passwordModalOpen"
      :source-id="passwordSourceId"
      :clients="clients"
      @close="passwordModalOpen = false"
      @saved="loadSources"
    />

    <ConfirmModal
      :open="Boolean(deleteTarget)"
      title="Видалення джерела"
      :message="`Видалити джерело «${deleteTarget?.name}» та всі його паролі?`"
      confirm-text="Видалити"
      danger
      @confirm="confirmDelete"
      @cancel="deleteTarget = null"
    />
  </div>
</template>

<style scoped>
.source-name-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}

.source-title {
  font-weight: 500;
}

.actions-cell {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
