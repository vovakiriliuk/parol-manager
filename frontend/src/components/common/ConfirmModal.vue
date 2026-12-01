<script setup>
import BaseModal from './BaseModal.vue'

defineProps({
  open: { type: Boolean, required: true },
  title: { type: String, default: 'Підтвердження' },
  message: { type: String, required: true },
  confirmText: { type: String, default: 'Підтвердити' },
  danger: { type: Boolean, default: false },
})

defineEmits(['confirm', 'cancel'])
</script>

<template>
  <BaseModal :open="open" :title="title" width="420px" @close="$emit('cancel')">
    <p class="confirm-text">{{ message }}</p>
    <template #footer>
      <button type="button" class="btn" @click="$emit('cancel')">Скасувати</button>
      <button
        type="button"
        class="btn"
        :class="danger ? 'btn-danger' : 'btn-primary'"
        @click="$emit('confirm')"
      >
        {{ confirmText }}
      </button>
    </template>
  </BaseModal>
</template>

<style scoped>
.confirm-text {
  margin: 0;
  color: var(--text);
}
</style>
