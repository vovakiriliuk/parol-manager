<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import SearchSelect from '../components/common/SearchSelect.vue'
import PasswordField from '../components/common/PasswordField.vue'
import ConfirmModal from '../components/common/ConfirmModal.vue'
import GrantAccessModal from '../components/users/GrantAccessModal.vue'
import { passwordsApi, sourcesApi, usersApi } from '../api/services'
import { routes } from '../router/routes'

const route = useRoute()
const router = useRouter()

const userId = computed(() => Number(route.params.id))
const user = ref(null)
const form = ref({ full_name: '', phone: '', login: '', password: '' })
const savingProfile = ref(false)
const confirmProfileOpen = ref(false)
const confirmDeleteOpen = ref(false)
const confirmBulkOpen = ref(false)
const profileMessage = ref('')

const search = ref('')
const selectedSourceId = ref(null)
const sourceOptions = ref([])
const passwords = ref([])
const loadingPwds = ref(false)
const grantModalOpen = ref(false)
const revealedIds = ref(new Set())

async function loadUser() {
  const res = await usersApi.get(userId.value)
  user.value = res
  form.value = {
    full_name: res.full_name,
    phone: res.phone,
    login: res.login,
    password: '',
  }
}

async function loadPasswords() {
  loadingPwds.value = true
  try {
    const res = await usersApi.passwords(userId.value, {
      search: search.value,
      source_id: selectedSourceId.value,
    })
    passwords.value = res.items
  } finally {
    loadingPwds.value = false
  }
}

async function loadSources() {
  const res = await sourcesApi.list()
  sourceOptions.value = res.items.map((s) => ({ value: s.id, label: s.name }))
}

function resetFilters() {
  search.value = ''
  selectedSourceId.value = null
}

async function saveProfile() {
  confirmProfileOpen.value = false
  savingProfile.value = true
  profileMessage.value = ''
  try {
    const payload = {
      full_name: form.value.full_name,
      phone: form.value.phone,
      login: form.value.login,
    }
    if (form.value.password) {
      payload.password = form.value.password
    }
    await usersApi.update(userId.value, payload)
    form.value.password = ''
    profileMessage.value = 'Профіль оновлено'
    await loadUser()
  } finally {
    savingProfile.value = false
  }
}

async function deleteUser() {
  confirmDeleteOpen.value = false
  await usersApi.remove(userId.value)
  router.push(routes.USERS)
}

async function bulkGenerate() {
  confirmBulkOpen.value = false
  const res = await passwordsApi.bulkGenerate(userId.value)
  profileMessage.value = `Оновлено паролів: ${res.updated_count}`
  await loadPasswords()
}

function toggleReveal(id) {
  const next = new Set(revealedIds.value)
  if (next.has(id)) next.delete(id)
  else next.add(id)
  revealedIds.value = next
}

watch([search, selectedSourceId], loadPasswords)

onMounted(() => {
  loadUser()
  loadSources()
  loadPasswords()
})
</script>

<template>
  <div>
    <div class="page-header">
      <div class="header-left">
        <button type="button" class="btn btn-sm" @click="router.push(routes.USERS)">
          <i class="fa-solid fa-arrow-left"></i>
          <span>Назад</span>
        </button>
        <h1 class="page-title">{{ user?.full_name || 'Користувач' }}</h1>
      </div>

      <div class="header-actions">
        <button type="button" class="btn" @click="confirmBulkOpen = true">
          <i class="fa-solid fa-wand-magic-sparkles"></i>
          <span>Масова генерація паролів</span>
        </button>
        <button type="button" class="btn btn-danger" @click="confirmDeleteOpen = true">
          <i class="fa-solid fa-trash"></i>
          <span>Видалити користувача</span>
        </button>
      </div>
    </div>

    <div v-if="user" class="card profile-card">
      <div class="profile-avatar">
        <div class="letter-avatar round big-avatar">{{ user.full_name.charAt(0) }}</div>
      </div>

      <div class="profile-grid">
        <div class="form-group">
          <label class="form-label">ПІБ</label>
          <input v-model="form.full_name" type="text" class="input" />
        </div>

        <div class="form-group">
          <label class="form-label">Номер телефону</label>
          <input v-model="form.phone" type="text" class="input" />
        </div>

        <div class="form-group">
          <label class="form-label">Логін</label>
          <input v-model="form.login" type="text" class="input" />
        </div>

        <div class="form-group">
          <label class="form-label">Новий пароль</label>
          <PasswordField v-model="form.password" placeholder="Залиште порожнім, щоб не змінювати" />
        </div>
      </div>

      <div class="profile-footer">
        <span v-if="profileMessage" class="success-msg">{{ profileMessage }}</span>
        <button
          type="button"
          class="btn btn-primary"
          :disabled="savingProfile"
          @click="confirmProfileOpen = true"
        >
          <i class="fa-solid fa-floppy-disk"></i>
          <span>Зберегти зміни</span>
        </button>
      </div>
    </div>

    <h2 class="section-title">Паролі</h2>

    <div class="card filters-bar">
      <div class="search-box">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input v-model="search" type="text" class="input" placeholder="Пошук по всіх полях..." />
      </div>

      <SearchSelect
        v-model="selectedSourceId"
        :options="sourceOptions"
        placeholder="Усі джерела"
      />

      <button type="button" class="btn" @click="resetFilters">
        <i class="fa-solid fa-rotate-left"></i>
        <span>Скинути фільтр</span>
      </button>

      <button type="button" class="btn btn-primary" @click="grantModalOpen = true">
        <i class="fa-solid fa-plus"></i>
        <span>Додати доступ</span>
      </button>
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
          <tr v-if="loadingPwds">
            <td colspan="4" class="empty-state">Завантаження...</td>
          </tr>
          <tr v-else-if="!passwords.length">
            <td colspan="4" class="empty-state">У користувача немає доступних паролів</td>
          </tr>
          <tr v-for="pwd in passwords" :key="pwd.id">
            <td>
              <div class="source-cell">
                <div class="letter-avatar">{{ pwd.source_name.charAt(0) }}</div>
                <span>{{ pwd.source_name }}</span>
              </div>
            </td>
            <td>{{ pwd.login }}</td>
            <td>
              <div class="pwd-cell">
                <span>{{ revealedIds.has(pwd.id) ? pwd.password : '••••••••••••' }}</span>
                <button type="button" class="icon-btn" @click="toggleReveal(pwd.id)">
                  <i
                    :class="
                      revealedIds.has(pwd.id) ? 'fa-solid fa-eye-slash' : 'fa-solid fa-eye'
                    "
                  ></i>
                </button>
              </div>
            </td>
            <td>
              <div class="rich-content" v-html="pwd.comment || '—'"></div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <GrantAccessModal
      :open="grantModalOpen"
      :user-id="userId"
      @close="grantModalOpen = false"
      @updated="() => { loadUser(); loadPasswords() }"
    />

    <ConfirmModal
      :open="confirmProfileOpen"
      title="Підтвердження зміни"
      message="Зберегти зміни профілю користувача?"
      confirm-text="Зберегти"
      @confirm="saveProfile"
      @cancel="confirmProfileOpen = false"
    />

    <ConfirmModal
      :open="confirmBulkOpen"
      title="Масова генерація паролів"
      message="Згенерувати нові паролі для всіх записів, доступних цьому користувачу?"
      confirm-text="Згенерувати"
      @confirm="bulkGenerate"
      @cancel="confirmBulkOpen = false"
    />

    <ConfirmModal
      :open="confirmDeleteOpen"
      title="Видалення користувача"
      :message="`Видалити користувача «${user?.full_name}»?`"
      confirm-text="Видалити"
      danger
      @confirm="deleteUser"
      @cancel="confirmDeleteOpen = false"
    />
  </div>
</template>

<style scoped>
.header-left,
.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.profile-card {
  padding: 22px;
  margin-bottom: 24px;
}

.profile-avatar {
  margin-bottom: 16px;
}

.big-avatar {
  width: 56px;
  height: 56px;
  font-size: 22px;
}

.profile-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 14px;
}

.profile-footer {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 14px;
  margin-top: 8px;
}

.success-msg {
  color: var(--success);
  font-size: 13px;
  font-weight: 500;
}

.section-title {
  margin: 0 0 12px;
  font-size: 18px;
  font-weight: 600;
}

.source-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.pwd-cell {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: ui-monospace, Consolas, monospace;
}

.icon-btn {
  border: none;
  background: transparent;
  color: var(--text-muted);
}
</style>
