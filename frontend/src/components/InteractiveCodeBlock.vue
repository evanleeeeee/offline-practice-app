<template>
  <div class="code-block-outer">
    <div v-if="title || languageLabel" class="code-block-header code-block-header-readonly">
      <span v-if="title" class="code-block-title-readonly">{{ title }}</span>
      <span v-if="languageLabel" class="code-block-lang-readonly">{{ languageLabel }}</span>
    </div>
    <div class="code-block-wrap">
      <div class="code-block-ln" aria-hidden="true">{{ lineNumbers }}</div>
      <div class="code-block-pre icb-body">
        <div v-for="(line, li) in lineParts" :key="li" class="icb-line">
          <template v-for="(part, pi) in line" :key="`${li}-${pi}`">
            <span v-if="part.kind === 'highlight'" :class="part.classes">{{ part.text }}</span>
            <span v-else class="rtv-code-blank-wrap">
              <span class="rtv-code-blank-sizer" aria-hidden="true">{{ blankSizerText(part) }}</span>
              <input
                class="rtv-code-blank-input"
                :value="blankValues[part.id] || ''"
                :disabled="disabled"
                :placeholder="`空${part.index}`"
                spellcheck="false"
                @input="onBlankInput(part.id, $event.target.value)"
              />
            </span>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { lowlight } from '@/components/CodeBlockExtension.js'
import { DEFAULT_CODE_LANGUAGE, CODE_BLOCK_LANGUAGES } from '@/utils/codeBlockLanguages.js'
import {
  codeBlockSegmentsFromJson,
  groupCodeBlockPartsByLine,
  lineCountFromSegments,
  renderCodeBlockParts,
} from '@/utils/codeBlockHighlight.js'

const props = defineProps({
  block: { type: Object, required: true },
  blankValues: { type: Object, default: () => ({}) },
  disabled: { type: Boolean, default: false },
})

const emit = defineEmits(['blank-input'])

const segments = computed(() => codeBlockSegmentsFromJson(props.block))
const language = computed(() => props.block.attrs?.language || DEFAULT_CODE_LANGUAGE)
const title = computed(() => props.block.attrs?.title || '')

const languageLabel = computed(() => {
  const lang = language.value
  return CODE_BLOCK_LANGUAGES.find((l) => l.value === lang)?.label || lang
})

const lineNumbers = computed(() => {
  const count = lineCountFromSegments(segments.value)
  return Array.from({ length: count }, (_, i) => String(i + 1)).join('\n')
})

const lineParts = computed(() =>
  groupCodeBlockPartsByLine(
    renderCodeBlockParts(segments.value, language.value, lowlight, DEFAULT_CODE_LANGUAGE)
  )
)

function onBlankInput(id, val) {
  emit('blank-input', id, val)
}

function blankSizerText(part) {
  const value = props.blankValues[part.id] || ''
  return value || `空${part.index}`
}
</script>

<style scoped>
.code-block-header-readonly {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 7px 10px;
  background: #0f172a;
  border-bottom: 1px solid #334155;
}

.code-block-title-readonly {
  flex: 1;
  color: #94a3b8;
  font-size: 13px;
}

.icb-body {
  display: block;
}

.icb-line {
  display: block;
  min-height: 1.55em;
  white-space: pre-wrap;
  word-break: break-word;
}

.rtv-code-blank-wrap {
  display: inline;
  position: relative;
  vertical-align: baseline;
  margin: 0 1px;
}

.rtv-code-blank-sizer,
.rtv-code-blank-input {
  font: inherit;
  font-size: inherit;
  line-height: inherit;
  padding: 0 4px;
  margin: 0;
  border: none;
  border-bottom: 2px solid #2dd4bf;
  border-radius: 2px;
  background: rgba(45, 212, 191, 0.12);
  color: #e2e8f0;
  box-sizing: border-box;
  min-width: 3ch;
  vertical-align: baseline;
  field-sizing: content;
}

.rtv-code-blank-sizer {
  display: inline-block;
  visibility: hidden;
  white-space: pre;
  min-height: 0;
  border-color: transparent;
  background: transparent;
  pointer-events: none;
  user-select: none;
}

.rtv-code-blank-input {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  min-width: 3ch;
}

.rtv-code-blank-input:focus {
  outline: none;
  background: rgba(45, 212, 191, 0.2);
  border-bottom-color: #5eead4;
}

.rtv-code-blank-input:disabled {
  opacity: 0.85;
}
</style>
