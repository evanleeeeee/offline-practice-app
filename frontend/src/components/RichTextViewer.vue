<template>
  <div v-if="interactive && hasBlanks" class="rtv">
    <template v-for="(chunk, i) in chunks" :key="i">
      <span v-if="chunk.kind === 'text'" class="rtv-text">{{ chunk.text }}</span>
      <span
        v-else-if="chunk.kind === 'blank'"
        class="rtv-blank-wrap"
      >
        <span class="rtv-blank-sizer" aria-hidden="true">{{ blankSizerText(chunk) }}</span>
        <input
          class="rtv-blank-input"
          :value="blankValues[chunk.id] || ''"
          :disabled="disabled"
          :placeholder="`空${chunk.index}`"
          @input="onBlankInput(chunk.id, $event.target.value)"
        />
      </span>
      <InteractiveCodeBlock
        v-else-if="chunk.kind === 'code'"
        :block="chunk.block"
        :blank-values="blankValues"
        :disabled="disabled"
        @blank-input="onBlankInput"
      />
    </template>
  </div>
  <editor-content v-else-if="editor" :editor="editor" class="rtv rtv-readonly" />
  <div v-else class="rtv rtv-text">{{ plainFallback }}</div>
</template>

<script setup>
import { computed, onBeforeUnmount, watch } from 'vue'
import { useEditor, EditorContent } from '@tiptap/vue-3'
import { collectFillBlankNodes, extractPlainText, isTiptapJson, parseDoc } from '@/utils/tiptap'
import { buildTiptapExtensions } from '@/utils/tiptapExtensions'
import InteractiveCodeBlock from '@/components/InteractiveCodeBlock.vue'

const props = defineProps({
  content: { type: String, default: '' },
  interactive: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
  modelValue: { type: String, default: '{}' },
})

const emit = defineEmits(['update:modelValue'])

const hasBlanks = computed(() => isTiptapJson(props.content) && collectFillBlankNodes(props.content).length > 0)

const blankValues = computed(() => {
  try {
    return JSON.parse(props.modelValue || '{}')
  } catch {
    return {}
  }
})

const plainFallback = computed(() => {
  if (!props.content) return ''
  if (isTiptapJson(props.content)) return extractPlainText(props.content)
  return props.content
})

const chunks = computed(() => {
  if (!hasBlanks.value) return []
  const doc = parseDoc(props.content)
  const out = []
  const walkInline = (nodes) => {
    for (const node of nodes || []) {
      if (node.type === 'text') out.push({ kind: 'text', text: node.text })
      else if (node.type === 'fillBlank') {
        out.push({
          kind: 'blank',
          id: node.attrs.id,
          index: node.attrs.index,
        })
      } else if (node.type === 'hardBreak') out.push({ kind: 'text', text: '\n' })
      else if (node.content) walkInline(node.content)
    }
  }
  for (const block of doc.content || []) {
    if (block.type === 'paragraph') {
      walkInline(block.content)
    } else if (block.type === 'codeBlock') {
      const hasCodeBlanks = (block.content || []).some((n) => n.type === 'fillBlank')
      if (hasCodeBlanks) {
        out.push({ kind: 'code', block })
      } else {
        const text = (block.content || []).map((c) => c.text || '').join('')
        out.push({ kind: 'text', text })
      }
    } else if (block.content) {
      walkInline(block.content)
    }
    out.push({ kind: 'text', text: '\n' })
  }
  if (out.length && out[out.length - 1].text === '\n') out.pop()
  return out
})

const editor = useEditor({
  content: parseDoc(props.content),
  extensions: buildTiptapExtensions({ enableFillBlank: true }),
  editable: false,
})

function onBlankInput(id, val) {
  emit('update:modelValue', JSON.stringify({ ...blankValues.value, [id]: val }))
}

function blankSizerText(chunk) {
  const value = blankValues.value[chunk.id] || ''
  return value || `空${chunk.index}`
}

watch(
  () => props.content,
  (val) => {
    if (props.interactive && collectFillBlankNodes(val).length) {
      const init = {}
      for (const b of collectFillBlankNodes(val)) init[b.id] = blankValues.value[b.id] || ''
      emit('update:modelValue', JSON.stringify(init))
    }
    if (editor.value && !props.interactive) {
      editor.value.commands.setContent(parseDoc(val), false)
    }
  },
  { immediate: true }
)

onBeforeUnmount(() => editor.value?.destroy())
</script>

<style scoped>
.rtv {
  line-height: 1.75;
}
.rtv-text {
  white-space: pre-wrap;
}
.rtv-readonly :deep(.ProseMirror) {
  outline: none;
  line-height: 1.75;
}
.rtv-readonly :deep(.ProseMirror p) {
  margin: 0 0 0.5em;
}
.rtv-readonly :deep(.ProseMirror img) {
  max-width: 100%;
  height: auto;
  border-radius: 6px;
  margin: 8px 0;
}
.rtv-readonly :deep(.fill-blank-tag) {
  display: inline-block;
  padding: 2px 10px;
  margin: 0 2px;
  border-radius: 6px;
  background: rgba(13, 148, 136, 0.12);
  color: #0d9488;
  font-size: 13px;
  font-weight: 600;
  border: 1px dashed #0d9488;
}
.rtv-readonly :deep(.code-block-pre .fill-blank-tag) {
  padding: 0 6px;
  margin: 0 1px;
  border-radius: 4px;
  font-size: 12px;
  background: rgba(45, 212, 191, 0.15);
  color: #5eead4;
  border: 1px dashed #2dd4bf;
}
.rtv-readonly :deep(.math-inline) {
  display: inline-block;
  padding: 0 4px;
  vertical-align: middle;
}
.rtv-blank-wrap {
  display: inline-grid;
  vertical-align: baseline;
  margin: 0 4px;
  max-width: 100%;
}
.rtv-blank-sizer,
.rtv-blank-input {
  grid-area: 1 / 1;
  font: inherit;
  font-size: inherit;
  line-height: inherit;
  padding: 4px 8px;
  border-bottom: 2px solid var(--app-accent, #0d9488);
  border-radius: 4px 4px 0 0;
  box-sizing: border-box;
  min-width: 80px;
}
.rtv-blank-sizer {
  visibility: hidden;
  white-space: pre;
  border-color: transparent;
  background: transparent;
  pointer-events: none;
  user-select: none;
}
.rtv-blank-input {
  width: 100%;
  margin: 0;
  border: none;
  border-bottom: 2px solid var(--app-accent, #0d9488);
  background: rgba(13, 148, 136, 0.06);
  field-sizing: content;
}
</style>
