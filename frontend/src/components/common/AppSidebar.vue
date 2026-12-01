<script setup>
import { useRoute, useRouter } from 'vue-router'
import { routes } from '../../router/routes'
import { useAuthStore } from '../../stores/auth'
import { useThemeStore } from '../../stores/theme'
import { ROLE_LABELS } from '../../constants/roles'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const themeStore = useThemeStore()

function handleLogout() {
  authStore.logout()
  router.push(routes.LOGIN)
}
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-brand">
      <i class="fa-solid fa-shield-halved"></i>
      <span>Parol System</span>
    </div>

    <nav class="sidebar-nav">
      <RouterLink
        :to="routes.HOME"
        class="nav-item"
        :class="{ active: route.path === routes.HOME || route.path.startsWith('/sources') }"
      >
        <i class="fa-solid fa-key"></i>
        <span>Список паролів</span>
      </RouterLink>

      <RouterLink
        :to="routes.CLIENTS"
        class="nav-item"
        :class="{ active: route.path.startsWith(routes.CLIENTS) }"
      >
        <i class="fa-solid fa-briefcase"></i>
        <span>Список клієнтів</span>
      </RouterLink>

      <RouterLink
        v-if="authStore.isAdmin"
        :to="routes.USERS"
        class="nav-item"
        :class="{ active: route.path.startsWith(routes.USERS) }"
      >
        <i class="fa-solid fa-users"></i>
        <span>Користувачі</span>
      </RouterLink>
    </nav>

    <div class="sidebar-footer">
      <div v-if="authStore.user" class="user-card">
        <div class="letter-avatar round">
          {{ authStore.user.full_name?.charAt(0) || 'U' }}
        </div>
        <div class="user-meta">
          <div class="user-name">{{ authStore.user.full_name }}</div>
          <div class="user-role">{{ ROLE_LABELS[authStore.user.role] }}</div>
        </div>
      </div>

      <button type="button" class="btn footer-btn" @click="themeStore.toggleTheme">
        <i :class="themeStore.isDark ? 'fa-solid fa-sun' : 'fa-solid fa-moon'"></i>
        <span>{{ themeStore.isDark ? 'Світла тема' : 'Темна тема' }}</span>
      </button>

      <button type="button" class="btn footer-btn" @click="handleLogout">
        <i class="fa-solid fa-right-from-bracket"></i>
        <span>Вийти</span>
      </button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 248px;
  flex-shrink: 0;
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  padding: 20px 14px;
  min-height: 100vh;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 10px 20px;
  font-size: 17px;
  font-weight: 600;
  color: var(--text);
}

.sidebar-brand i {
  color: var(--primary);
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--radius);
  color: var(--text-muted);
  font-weight: 500;
  transition: background 0.15s, color 0.15s;
}

.nav-item:hover {
  background: var(--surface-hover);
  color: var(--text);
}

.nav-item.active {
  background: var(--primary-soft);
  color: var(--primary);
}

.sidebar-footer {
  border-top: 1px solid var(--border);
  padding-top: 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.user-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 6px 6px;
}

.user-meta {
  min-width: 0;
}

.user-name {
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  font-size: 12px;
  color: var(--text-muted);
}

.footer-btn {
  width: 100%;
  justify-content: flex-start;
}
</style>
