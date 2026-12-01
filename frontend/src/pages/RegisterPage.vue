<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { routes } from '../router/routes'

const router = useRouter()
const authStore = useAuthStore()

const fullName = ref('')
const phone = ref('')
const login = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function submit() {
  if (!fullName.value.trim() || !phone.value.trim() || !login.value.trim() || !password.value) {
    error.value = 'Заповніть усі поля'
    return
  }
  loading.value = true
  error.value = ''
  try {
    await authStore.register({
      full_name: fullName.value.trim(),
      phone: phone.value.trim(),
      login: login.value.trim(),
      password: password.value,
    })
    router.push(routes.HOME)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <form class="card auth-card" @submit.prevent="submit">
    <div class="auth-header">
      <i class="fa-solid fa-user-plus auth-logo"></i>
      <h1 class="auth-title">Реєстрація</h1>
    </div>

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
      <input v-model="password" type="password" class="input" placeholder="Пароль" />
    </div>

    <p v-if="error" class="error-text">{{ error }}</p>

    <button type="submit" class="btn btn-primary auth-submit" :disabled="loading">
      <span>Зареєструватися</span>
    </button>

    <p class="auth-link">
      Вже є акаунт?
      <RouterLink :to="routes.LOGIN">Увійти</RouterLink>
    </p>
  </form>
</template>

<style scoped>
.auth-card {
  width: 100%;
  max-width: 380px;
  padding: 28px;
}

.auth-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
}

.auth-logo {
  font-size: 22px;
  color: var(--primary);
}

.auth-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.auth-submit {
  width: 100%;
  margin-top: 6px;
}

.auth-link {
  margin: 16px 0 0;
  text-align: center;
  font-size: 13px;
  color: var(--text-muted);
}
</style>
