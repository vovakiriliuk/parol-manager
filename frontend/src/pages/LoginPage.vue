<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useThemeStore } from '../stores/theme'
import { routes } from '../router/routes'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const themeStore = useThemeStore()

const login = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function submit() {
  if (!login.value.trim() || !password.value) {
    error.value = 'Введіть логін і пароль'
    return
  }
  loading.value = true
  error.value = ''
  try {
    await authStore.login({ login: login.value.trim(), password: password.value })
    const redirect = route.query.redirect || routes.HOME
    router.push(String(redirect))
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
      <div class="auth-header-left">
        <i class="fa-solid fa-shield-halved auth-logo"></i>
        <h1 class="auth-title">Вхід у систему</h1>
      </div>
      <button
        type="button"
        class="btn btn-sm btn-icon"
        title="Змінити тему"
        @click="themeStore.toggleTheme"
      >
        <i :class="themeStore.isDark ? 'fa-solid fa-sun' : 'fa-solid fa-moon'"></i>
      </button>
    </div>

    <div class="form-group">
      <label class="form-label">Логін</label>
      <input v-model="login" type="text" class="input" placeholder="Введіть логін" />
    </div>

    <div class="form-group">
      <label class="form-label">Пароль</label>
      <input v-model="password" type="password" class="input" placeholder="Введіть пароль" />
    </div>

    <p v-if="error" class="error-text">{{ error }}</p>

    <button type="submit" class="btn btn-primary auth-submit" :disabled="loading">
      <i class="fa-solid fa-right-to-bracket"></i>
      <span>Увійти</span>
    </button>

    <p class="auth-link">
      Немає акаунту?
      <RouterLink :to="routes.REGISTER">Реєстрація</RouterLink>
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
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 20px;
}

.auth-header-left {
  display: flex;
  align-items: center;
  gap: 10px;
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
