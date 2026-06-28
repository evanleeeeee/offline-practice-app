<template>
  <el-tooltip
    v-if="html"
    placement="top-start"
    :show-after="300"
    popper-class="stem-preview-tooltip"
  >
    <template #content>
      <div class="stem-preview-tip" v-html="html" />
    </template>
    <div class="stem-preview" v-html="html" />
  </el-tooltip>
  <span v-else class="stem-preview-empty">—</span>
</template>

<script setup>
import { computed } from 'vue'
import katex from 'katex'
import { stemPreviewHtml, stemPreviewText } from '@/utils/tiptap'

const props = defineProps({
  content: { type: String, default: '' },
})

function renderMath(latex) {
  try {
    return katex.renderToString(latex || '', { throwOnError: false, displayMode: false })
  } catch {
    return latex || ''
  }
}

const html = computed(() => stemPreviewHtml(props.content, renderMath))
const plainText = computed(() => stemPreviewText(props.content))

defineExpose({ plainText })
</script>

<style scoped>
.stem-preview {
  line-height: 1.55;
  max-height: 3.1em;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  word-break: break-word;
}

.stem-preview-empty {
  color: var(--app-text-muted, #999);
}

.stem-preview :deep(.sp-line) {
  display: inline;
}

.stem-preview :deep(.sp-line + .sp-line)::before {
  content: ' ';
}

.stem-preview :deep(.sp-blank) {
  display: inline-block;
  padding: 0 6px;
  margin: 0 2px;
  border-bottom: 1px dashed #0d9488;
  color: #0d9488;
  font-size: 12px;
}

.stem-preview :deep(.sp-tag) {
  display: inline-block;
  padding: 0 4px;
  margin: 0 2px;
  font-size: 12px;
  color: #64748b;
  background: #f1f5f9;
  border-radius: 4px;
}

.stem-preview :deep(.sp-img) {
  max-height: 1.4em;
  max-width: 80px;
  vertical-align: middle;
  border-radius: 4px;
  object-fit: contain;
}

.stem-preview :deep(.sp-code),
.stem-preview :deep(.sp-inline-code) {
  font-family: ui-monospace, monospace;
  font-size: 12px;
  padding: 1px 4px;
  background: #f1f5f9;
  border-radius: 4px;
  color: #334155;
}

.stem-preview :deep(.katex) {
  font-size: 1em;
}
</style>

<style>
.stem-preview-tooltip {
  max-width: min(520px, 90vw) !important;
}

.stem-preview-tip {
  line-height: 1.65;
  max-height: 320px;
  overflow: auto;
}

.stem-preview-tip .sp-img {
  max-width: 100%;
  max-height: 120px;
  display: block;
  margin: 4px 0;
  border-radius: 6px;
}

.stem-preview-tip .sp-code {
  display: block;
  white-space: pre-wrap;
  padding: 8px 10px;
  background: #1e293b;
  color: #e2e8f0;
  border-radius: 6px;
  font-size: 12px;
  margin: 4px 0;
}
</style>
