<script setup>
import { onBeforeUnmount, watch } from 'vue'
import { EditorContent, useEditor } from '@tiptap/vue-3'
import StarterKit from '@tiptap/starter-kit'
import Link from '@tiptap/extension-link'

const props = defineProps({
  modelValue: { type: String, default: '' },
  editable: { type: Boolean, default: true },
})

const emit = defineEmits(['update:modelValue'])

const editor = useEditor({
  content: props.modelValue || '',
  editable: props.editable,
  extensions: [
    StarterKit,
    Link.configure({
      openOnClick: false,
    }),
  ],
  onUpdate: ({ editor: ed }) => {
    emit('update:modelValue', ed.getHTML())
  },
})

watch(
  () => props.modelValue,
  (val) => {
    if (!editor.value) return
    if (editor.value.getHTML() !== (val || '')) {
      editor.value.commands.setContent(val || '', false)
    }
  }
)

watch(
  () => props.editable,
  (val) => {
    if (editor.value) editor.value.setEditable(val)
  }
)

function setLink() {
  if (!editor.value) return
  const previousUrl = editor.value.getAttributes('link').href || ''
  const url = window.prompt('URL посилання', previousUrl)
  if (url === null) return
  if (url === '') {
    editor.value.chain().focus().extendMarkRange('link').unsetLink().run()
    return
  }
  editor.value.chain().focus().extendMarkRange('link').setLink({ href: url }).run()
}

onBeforeUnmount(() => {
  editor.value?.destroy()
})
</script>

<template>
  <div class="rte-wrap" :class="{ readonly: !editable }">
    <div v-if="editable && editor" class="rte-toolbar">
      <button
        type="button"
        class="rte-btn"
        :class="{ active: editor.isActive('paragraph') }"
        title="Абзац"
        @click="editor.chain().focus().setParagraph().run()"
      >
        <i class="fa-solid fa-paragraph"></i>
      </button>
      <button
        type="button"
        class="rte-btn"
        :class="{ active: editor.isActive('bold') }"
        title="Жирний"
        @click="editor.chain().focus().toggleBold().run()"
      >
        <i class="fa-solid fa-bold"></i>
      </button>
      <button
        type="button"
        class="rte-btn"
        :class="{ active: editor.isActive('italic') }"
        title="Курсив"
        @click="editor.chain().focus().toggleItalic().run()"
      >
        <i class="fa-solid fa-italic"></i>
      </button>
      <button
        type="button"
        class="rte-btn"
        :class="{ active: editor.isActive('bulletList') }"
        title="Маркований список"
        @click="editor.chain().focus().toggleBulletList().run()"
      >
        <i class="fa-solid fa-list-ul"></i>
      </button>
      <button
        type="button"
        class="rte-btn"
        :class="{ active: editor.isActive('orderedList') }"
        title="Нумерований список"
        @click="editor.chain().focus().toggleOrderedList().run()"
      >
        <i class="fa-solid fa-list-ol"></i>
      </button>
      <button
        type="button"
        class="rte-btn"
        :class="{ active: editor.isActive('link') }"
        title="Посилання"
        @click="setLink"
      >
        <i class="fa-solid fa-link"></i>
      </button>
    </div>
    <EditorContent :editor="editor" class="rte-content" />
  </div>
</template>

<style scoped>
.rte-wrap {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  overflow: hidden;
}

.rte-wrap.readonly {
  border-color: transparent;
  background: transparent;
}

.rte-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  padding: 6px 8px;
  border-bottom: 1px solid var(--border);
  background: var(--surface-alt);
}

.rte-btn {
  border: none;
  background: transparent;
  color: var(--text-muted);
  padding: 5px 8px;
  border-radius: 6px;
}

.rte-btn:hover {
  background: var(--surface-hover);
  color: var(--text);
}

.rte-btn.active {
  background: var(--primary-soft);
  color: var(--primary);
}

.rte-content :deep(.ProseMirror) {
  padding: 10px 12px;
  min-height: 84px;
  outline: none;
}

.rte-wrap.readonly .rte-content :deep(.ProseMirror) {
  padding: 0;
  min-height: auto;
}

.rte-content :deep(p) {
  margin: 0 0 6px;
}

.rte-content :deep(p:last-child) {
  margin-bottom: 0;
}

.rte-content :deep(ul),
.rte-content :deep(ol) {
  margin: 4px 0;
  padding-left: 18px;
}
</style>
