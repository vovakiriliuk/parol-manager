import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { THEMES, THEME_STORAGE_KEY } from '../constants/theme'

export const useThemeStore = defineStore('theme', () => {
  const theme = ref(localStorage.getItem(THEME_STORAGE_KEY) || THEMES.LIGHT)
  const isDark = computed(() => theme.value === THEMES.DARK)

  function applyTheme(value) {
    document.documentElement.setAttribute('data-theme', value)
  }

  function initTheme() {
    applyTheme(theme.value)
  }

  function toggleTheme() {
    theme.value = isDark.value ? THEMES.LIGHT : THEMES.DARK
    localStorage.setItem(THEME_STORAGE_KEY, theme.value)
    applyTheme(theme.value)
  }

  return {
    theme,
    isDark,
    initTheme,
    toggleTheme,
  }
})
