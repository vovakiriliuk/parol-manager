<script setup>
import { ref, watch } from 'vue'
import BaseModal from '../common/BaseModal.vue'
import { clientsApi, passwordsApi, usersApi } from '../../api/services'

const props = defineProps({
  open: { type: Boolean, required: true },
  userId: { type: Number, required: true },
})

const emit = defineEmits(['close', 'updated'])

const activeTab = ref('passwords')
const search = ref('')
const passwords = ref([])
const clients = ref([])
const selectedClient = ref(null)
const clientPasswordsSearch = ref('')
const clientPasswords = ref([])
const selectedPasswordIds = ref([])
const loading = ref(false)
const saving = ref(false)

async function loadTabData() {
  loading.value = true
  try {
    if (activeTab.value === 'passwords') {
      const res = await passwordsApi.list({ search: search.value })
      passwords.value = res.items
    } else {
      const res = await clientsApi.list({ search: search.value })
      clients.value = res.items
    }
  } finally {
    loading.value = false
  }
}

async function loadClientPasswords() {
  if (!selectedClient.value) return
  loading.value = true
  try {
    const res = await clientsApi.passwords(selectedClient.value.id, {
      search: clientPasswordsSearch.value,
    })
    clientPasswords.value = res.items
  } finally {
    loading.value = false
  }
}

watch(
  () => props.open,
  (val) => {
    if (!val) return
    activeTab.value = 'passwords'
    search.value = ''
    selectedClient.value = null
    clientPasswordsSearch.value = ''
    selectedPasswordIds.value = []
    loadTabData()
  }
)

watch([activeTab, search], () => {
  if (props.open && !selectedClient.value) {
    loadTabData()
  }
})

watch(clientPasswordsSearch, () => {
  if (props.open && selectedClient.value) {
    loadClientPasswords()
  }
})

function switchTab(tab) {
  activeTab.value = tab
  selectedClient.value = null
  selectedPasswordIds.value = []
  search.value = ''
}

function openClient(client) {
  selectedClient.value = client
  clientPasswordsSearch.value = ''
  selectedPasswordIds.value = []
  loadClientPasswords()
}

async function grantSinglePassword(pwdId) {
  saving.value = true
  try {
    await usersApi.grantPasswords(props.userId, [pwdId])
    emit('updated')
    emit('close')
  } finally {
    saving.value = false
  }
}

async function grantSelectedClientPasswords() {
  if (!selectedClient.value || !selectedPasswordIds.value.length) return
  saving.value = true
  try {
    await usersApi.grantClient(
      props.userId,
      selectedClient.value.id,
      selectedPasswordIds.value
    )
    emit('updated')
    emit('close')
  } finally {
    saving.value = false
  }
}

async function grantWholeClient(client) {
  saving.value = true
  try {
    await usersApi.grantClient(props.userId, client.id, null)
    emit('updated')
    emit('close')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <BaseModal :open="open" title="Додати доступ" width="820px" @close="$emit('close')">
    <div class="tabs">
      <button
        type="button"
        class="tab-btn"
        :class="{ active: activeTab === 'passwords' }"
        @click="switchTab('passwords')"
      >
        Паролі
      </button>
      <button
        type="button"
        class="tab-btn"
        :class="{ active: activeTab === 'clients' }"
        @click="switchTab('clients')"
      >
        Клієнти
      </button>
    </div>

    <template v-if="activeTab === 'passwords'">
      <div class="filters-bar card">
        <div class="search-box">
          <i class="fa-solid fa-magnifying-glass"></i>
          <input v-model="search" type="text" class="input" placeholder="Пошук по всіх полях..." />
        </div>
      </div>

      <div class="card table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>Джерело</th>
              <th>Логін</th>
              <th>Пароль</th>
              <th>Коментар</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="4" class="empty-state">Завантаження...</td>
            </tr>
            <tr v-else-if="!passwords.length">
              <td colspan="4" class="empty-state">Паролі не знайдено</td>
            </tr>
            <tr
              v-for="pwd in passwords"
              :key="pwd.id"
              class="clickable"
              @click="grantSinglePassword(pwd.id)"
            >
              <td>{{ pwd.source_name }}</td>
              <td>{{ pwd.login }}</td>
              <td>••••••••</td>
              <td>
                <div class="rich-content" v-html="pwd.comment || '—'"></div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <template v-else>
      <template v-if="!selectedClient">
        <div class="filters-bar card">
          <div class="search-box">
            <i class="fa-solid fa-magnifying-glass"></i>
            <input v-model="search" type="text" class="input" placeholder="Пошук по клієнтах..." />
          </div>
        </div>

        <div class="card table-wrap">
          <table class="table">
            <thead>
              <tr>
                <th>ПІБ</th>
                <th>Номер телефону</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="loading">
                <td colspan="3" class="empty-state">Завантаження...</td>
              </tr>
              <tr v-else-if="!clients.length">
                <td colspan="3" class="empty-state">Клієнтів не знайдено</td>
              </tr>
              <tr
                v-for="cli in clients"
                :key="cli.id"
                class="clickable"
                @click="openClient(cli)"
              >
                <td>{{ cli.full_name }}</td>
                <td>{{ cli.phone }}</td>
                <td style="text-align: right" @click.stop>
                  <button
                    type="button"
                    class="btn btn-sm"
                    :disabled="saving"
                    @click="grantWholeClient(cli)"
                  >
                    <i class="fa-solid fa-link"></i>
                    <span>Доступ до всіх паролів клієнта</span>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>

      <template v-else>
        <div class="client-back">
          <button type="button" class="btn btn-sm" @click="selectedClient = null">
            <i class="fa-solid fa-arrow-left"></i>
            <span>Назад до клієнтів</span>
          </button>
          <strong>{{ selectedClient.full_name }}</strong>
        </div>

        <div class="filters-bar card">
          <div class="search-box">
            <i class="fa-solid fa-magnifying-glass"></i>
            <input
              v-model="clientPasswordsSearch"
              type="text"
              class="input"
              placeholder="Пошук по паролях клієнта..."
            />
          </div>
          <button
            type="button"
            class="btn btn-primary"
            :disabled="!selectedPasswordIds.length || saving"
            @click="grantSelectedClientPasswords"
          >
            <i class="fa-solid fa-check"></i>
            <span>Додати доступи ({{ selectedPasswordIds.length }})</span>
          </button>
        </div>

        <div class="card table-wrap">
          <table class="table">
            <thead>
              <tr>
                <th style="width: 40px"></th>
                <th>Джерело</th>
                <th>Логін</th>
                <th>Пароль</th>
                <th>Коментар</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="loading">
                <td colspan="5" class="empty-state">Завантаження...</td>
              </tr>
              <tr v-else-if="!clientPasswords.length">
                <td colspan="5" class="empty-state">У клієнта немає паролів</td>
              </tr>
              <tr v-for="pwd in clientPasswords" :key="pwd.id">
                <td>
                  <input
                    v-model="selectedPasswordIds"
                    type="checkbox"
                    :value="pwd.id"
                  />
                </td>
                <td>{{ pwd.source_name }}</td>
                <td>{{ pwd.login }}</td>
                <td>••••••••</td>
                <td>
                  <div class="rich-content" v-html="pwd.comment || '—'"></div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </template>
  </BaseModal>
</template>

<style scoped>
.tabs {
  display: flex;
  gap: 8px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 16px;
}

.tab-btn {
  padding: 8px 16px;
  border: none;
  background: transparent;
  color: var(--text-muted);
  font-weight: 500;
  border-bottom: 2px solid transparent;
}

.tab-btn.active {
  color: var(--primary);
  border-bottom-color: var(--primary);
}

.client-back {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
</style>
