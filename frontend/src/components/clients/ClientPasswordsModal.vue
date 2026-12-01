<script setup>
import { ref, watch } from 'vue'
import BaseModal from '../common/BaseModal.vue'
import ConfirmModal from '../common/ConfirmModal.vue'
import InlineEditable from '../common/InlineEditable.vue'
import RichTextEditor from '../common/RichTextEditor.vue'
import CreatePasswordModal from '../CreatePasswordModal.vue'
import { clientsApi, passwordsApi, sourcesApi } from '../../api/services'
import { useAuthStore } from '../../stores/auth'

const props = defineProps({
  open: { type: Boolean, required: true },
  client: { type: Object, default: null },
})

const emit = defineEmits(['close', 'updated'])
const authStore = useAuthStore()

const search = ref('')
const passwords = ref([])
const sources = ref([])
const loading = ref(false)
const createOpen = ref(false)

const editingCommentId = ref(null)
const commentDraft = ref('')
const confirmCommentOpen = ref(false)
const pendingCommentPwdId = ref(null)

async function loadData() {
  if (!props.client) return
  loading.value = true
  try {
    const [pwdRes, srcRes] = await Promise.all([
      clientsApi.passwords(props.client.id, { search: search.value }),
      sourcesApi.list(),
    ])
    passwords.value = pwdRes.items
    sources.value = srcRes.items
  } finally {
    loading.value = false
  }
}

watch(
  () => [props.open, props.client],
  ([isOpen]) => {
    if (isOpen) {
      search.value = ''
      editingCommentId.value = null
      loadData()
    }
  }
)

watch(search, () => {
  if (props.open) loadData()
})

async function updateField(pwdId, field, value) {
  await passwordsApi.update(pwdId, { [field]: value })
  await loadData()
  emit('updated')
}

function startEditComment(pwd) {
  editingCommentId.value = pwd.id
  commentDraft.value = pwd.comment || ''
}

function requestSaveComment(pwdId) {
  pendingCommentPwdId.value = pwdId
  confirmCommentOpen.value = true
}

async function confirmSaveComment() {
  confirmCommentOpen.value = false
  if (pendingCommentPwdId.value !== null) {
    await updateField(pendingCommentPwdId.value, 'comment', commentDraft.value)
  }
  editingCommentId.value = null
  pendingCommentPwdId.value = null
}
</script>

<template>
  <BaseModal
    :open="open"
    :title="`Паролі клієнта: ${client?.full_name || ''}`"
    width="860px"
    @close="$emit('close')"
  >
    <div class="filters-bar card">
      <div class="search-box">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input v-model="search" type="text" class="input" placeholder="Пошук по всіх полях..." />
      </div>
      <button
        v-if="authStore.isAdmin"
        type="button"
        class="btn btn-primary"
        @click="createOpen = true"
      >
        <i class="fa-solid fa-plus"></i>
        <span>Додати пароль</span>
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
          <tr v-if="loading">
            <td colspan="4" class="empty-state">Завантаження...</td>
          </tr>
          <tr v-else-if="!passwords.length">
            <td colspan="4" class="empty-state">Паролі не знайдено</td>
          </tr>
          <tr v-for="pwd in passwords" :key="pwd.id">
            <td>
              <div class="source-cell">
                <div class="letter-avatar">{{ pwd.source_name.charAt(0) }}</div>
                <span>{{ pwd.source_name }}</span>
              </div>
            </td>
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
            <td class="comment-cell">
              <div v-if="editingCommentId === pwd.id">
                <RichTextEditor v-model="commentDraft" />
                <div class="comment-actions">
                  <button
                    type="button"
                    class="btn btn-sm btn-primary"
                    @click="requestSaveComment(pwd.id)"
                  >
                    Зберегти
                  </button>
                  <button
                    type="button"
                    class="btn btn-sm"
                    @click="editingCommentId = null"
                  >
                    Скасувати
                  </button>
                </div>
              </div>
              <div v-else class="comment-view">
                <div class="rich-content" v-html="pwd.comment || '—'"></div>
                <button
                  v-if="authStore.isAdmin"
                  type="button"
                  class="btn btn-sm btn-icon"
                  title="Редагувати коментар"
                  @click="startEditComment(pwd)"
                >
                  <i class="fa-solid fa-pen"></i>
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <CreatePasswordModal
      :open="createOpen"
      :client-id="client?.id || null"
      :sources="sources"
      @close="createOpen = false"
      @saved="() => { loadData(); emit('updated') }"
    />

    <ConfirmModal
      :open="confirmCommentOpen"
      title="Підтвердження зміни"
      message="Зберегти новий коментар?"
      confirm-text="Зберегти"
      @confirm="confirmSaveComment"
      @cancel="confirmCommentOpen = false"
    />
  </BaseModal>
</template>

<style scoped>
.source-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.comment-cell {
  min-width: 240px;
}

.comment-view {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}

.comment-actions {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}
</style>
