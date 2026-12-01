<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import StatDashboard from '../components/common/StatDashboard.vue'
import ConfirmModal from '../components/common/ConfirmModal.vue'
import ClientFormModal from '../components/clients/ClientFormModal.vue'
import ClientPasswordsModal from '../components/clients/ClientPasswordsModal.vue'
import { clientsApi } from '../api/services'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()

const search = ref('')
const clients = ref([])
const totalClients = ref(0)
const totalPasswords = ref(0)
const loading = ref(false)

const formModalOpen = ref(false)
const editingClient = ref(null)
const passwordsModalClient = ref(null)
const deleteTarget = ref(null)

const stats = computed(() => [
  { label: 'Кількість клієнтів', value: totalClients.value, icon: 'fa-solid fa-briefcase' },
  { label: 'Кількість паролів', value: totalPasswords.value, icon: 'fa-solid fa-key' },
])

async function loadClients() {
  loading.value = true
  try {
    const res = await clientsApi.list({ search: search.value })
    clients.value = res.items
    totalClients.value = res.total_clients
    totalPasswords.value = res.total_passwords
  } finally {
    loading.value = false
  }
}

function openCreateClient() {
  editingClient.value = null
  formModalOpen.value = true
}

function openEditClient(client) {
  if (!authStore.isAdmin) return
  editingClient.value = client
  formModalOpen.value = true
}

async function confirmDelete() {
  if (!deleteTarget.value) return
  await clientsApi.remove(deleteTarget.value.id)
  deleteTarget.value = null
  await loadClients()
}

watch(search, loadClients)
onMounted(loadClients)
</script>

<template>
  <div>
    <div class="page-header">
      <h1 class="page-title">Список клієнтів</h1>
    </div>

    <StatDashboard :items="stats" />

    <div class="card filters-bar">
      <div class="search-box">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input v-model="search" type="text" class="input" placeholder="Пошук по всіх полях..." />
      </div>

      <button
        v-if="authStore.isAdmin"
        type="button"
        class="btn btn-primary"
        @click="openCreateClient"
      >
        <i class="fa-solid fa-plus"></i>
        <span>Додати клієнта</span>
      </button>
    </div>

    <div class="card table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>ПІБ</th>
            <th>Телефон</th>
            <th>Кількість джерел</th>
            <th>Кількість паролів</th>
            <th style="text-align: right">Дії</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading">
            <td colspan="5" class="empty-state">Завантаження...</td>
          </tr>
          <tr v-else-if="!clients.length">
            <td colspan="5" class="empty-state">Клієнтів не знайдено</td>
          </tr>
          <tr
            v-for="cli in clients"
            :key="cli.id"
            :class="{ clickable: authStore.isAdmin }"
            @click="openEditClient(cli)"
          >
            <td>
              <div class="client-cell">
                <div class="letter-avatar round">{{ cli.full_name.charAt(0) }}</div>
                <span class="client-name">{{ cli.full_name }}</span>
              </div>
            </td>
            <td>{{ cli.phone }}</td>
            <td>{{ cli.sources_count }}</td>
            <td>{{ cli.passwords_count }}</td>
            <td class="actions-cell" @click.stop>
              <button
                type="button"
                class="btn btn-sm"
                @click="passwordsModalClient = cli"
              >
                <i class="fa-solid fa-key"></i>
                <span>Додати пароль</span>
              </button>
              <button
                v-if="authStore.isAdmin"
                type="button"
                class="btn btn-sm btn-danger btn-icon"
                title="Видалити"
                @click="deleteTarget = cli"
              >
                <i class="fa-solid fa-trash"></i>
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <ClientFormModal
      :open="formModalOpen"
      :client="editingClient"
      @close="formModalOpen = false"
      @saved="loadClients"
    />

    <ClientPasswordsModal
      :open="Boolean(passwordsModalClient)"
      :client="passwordsModalClient"
      @close="passwordsModalClient = null"
      @updated="loadClients"
    />

    <ConfirmModal
      :open="Boolean(deleteTarget)"
      title="Видалення клієнта"
      :message="`Видалити клієнта «${deleteTarget?.full_name}»?`"
      confirm-text="Видалити"
      danger
      @confirm="confirmDelete"
      @cancel="deleteTarget = null"
    />
  </div>
</template>

<style scoped>
.client-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.client-name {
  font-weight: 500;
}

.actions-cell {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
