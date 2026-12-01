<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppSidebar from './components/common/AppSidebar.vue'
import { routes } from './router/routes'

const route = useRoute()

const isAuthPage = computed(
  () => route.path === routes.LOGIN || route.path === routes.REGISTER
)
</script>

<template>
  <div v-if="isAuthPage" class="auth-shell">
    <RouterView />
  </div>
  <div v-else class="app-shell">
    <AppSidebar />
    <main class="main-content">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  min-height: 100vh;
}

.main-content {
  flex: 1;
  min-width: 0;
  padding: 28px 32px;
}

.auth-shell {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
</style>
