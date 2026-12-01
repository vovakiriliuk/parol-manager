<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps({
  modelValue: { type: [String, Number, null], default: null },
  options: { type: Array, required: true },
  placeholder: { type: String, default: 'Оберіть...' },
})

const emit = defineEmits(['update:modelValue'])

const rootRef = ref(null)
const isOpen = ref(false)
const query = ref('')

const selectedLabel = computed(() => {
  const found = props.options.find((o) => o.value === props.modelValue)
  return found ? found.label : ''
})

const filteredOptions = computed(() => {
  const q = query.value.trim().toLowerCase()
  if (!q) return props.options
  return props.options.filter((o) => o.label.toLowerCase().includes(q))
})

function toggle() {
  isOpen.value = !isOpen.value
  if (isOpen.value) query.value = ''
}

function selectOption(value) {
  emit('update:modelValue', value)
  isOpen.value = false
  query.value = ''
}

function clearSelection() {
  emit('update:modelValue', null)
  isOpen.value = false
}

function handleClickOutside(e) {
  if (rootRef.value && !rootRef.value.contains(e.target)) {
    isOpen.value = false
  }
}

onMounted(() => document.addEventListener('click', handleClickOutside))
onBeforeUnmount(() => document.removeEventListener('click', handleClickOutside))
</script>

<template>
  <div ref="rootRef" class="search-select">
    <button type="button" class="input select-trigger" @click="toggle">
      <span :class="{ muted: !selectedLabel }">
        {{ selectedLabel || placeholder }}
      </span>
      <span class="select-actions">
        <i
          v-if="modelValue !== null && modelValue !== ''"
          class="fa-solid fa-xmark clear-icon"
          @click.stop="clearSelection"
        ></i>
        <i class="fa-solid fa-chevron-down chevron"></i>
      </span>
    </button>

    <div v-if="isOpen" class="select-dropdown card">
      <div class="dropdown-search">
        <input
          v-model="query"
          type="text"
          class="input"
          placeholder="Пошук..."
          @click.stop
        />
      </div>
      <div class="dropdown-list">
        <div
          v-if="!filteredOptions.length"
          class="dropdown-empty"
        >
          Нічого не знайдено
        </div>
        <button
          v-for="opt in filteredOptions"
          :key="opt.value"
          type="button"
          class="dropdown-item"
          :class="{ active: opt.value === modelValue }"
          @click="selectOption(opt.value)"
        >
          {{ opt.label }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.search-select {
  position: relative;
  min-width: 200px;
}

.select-trigger {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  text-align: left;
  cursor: pointer;
}

.muted {
  color: var(--text);
}

.select-actions {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--text-muted);
}

.clear-icon:hover {
  color: var(--danger);
}

.chevron {
  font-size: 11px;
}

.select-dropdown {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  z-index: 50;
  box-shadow: var(--shadow-lg);
}

.dropdown-search {
  padding: 8px;
  border-bottom: 1px solid var(--border);
}

.dropdown-list {
  max-height: 220px;
  overflow-y: auto;
  padding: 4px;
}

.dropdown-item {
  width: 100%;
  text-align: left;
  padding: 8px 10px;
  border: none;
  background: transparent;
  border-radius: 6px;
  color: var(--text);
}

.dropdown-item:hover {
  background: var(--surface-hover);
}

.dropdown-item.active {
  background: var(--primary-soft);
  color: var(--primary);
  font-weight: 500;
}

.dropdown-empty {
  padding: 12px;
  text-align: center;
  color: var(--text-muted);
  font-size: 13px;
}
</style>
