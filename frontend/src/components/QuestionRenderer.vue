<template>
  <div class="question-render">
    <div class="meta">
      <el-tag size="small" effect="light" round>{{ typeLabel }}</el-tag>
      <el-tag size="small" type="info" effect="plain" round>难度 {{ question.difficulty }}</el-tag>
      <span v-if="question.category" class="cat">{{ question.category.subject_name }} / {{ question.category.name }}</span>
    </div>

    <div v-if="question.type === 'fill'" class="stem">
      <RichTextViewer
        :content="question.stem"
        interactive
        :disabled="showResult"
        :model-value="fillAnswerJson"
        @update:model-value="onFillUpdate"
      />
    </div>
    <div v-else-if="isRichStem" class="stem">
      <RichTextViewer :content="question.stem" />
    </div>
    <div v-else class="stem">{{ question.stem }}</div>

    <div v-if="showOptions" class="options">
      <div
        v-for="opt in question.options"
        :key="opt.label"
        class="option"
        :class="optionClass(opt.label)"
        @click="onOptionClick(opt.label)"
      >
        <span class="opt-label">{{ opt.label }}</span>
        <span class="opt-content">
          <RichTextViewer v-if="isRichContent(opt.content)" :content="opt.content" />
          <template v-else>{{ opt.content }}</template>
        </span>
      </div>
    </div>

    <el-radio-group
      v-else-if="question.type === 'judge'"
      :model-value="selected"
      :disabled="showResult"
      @update:model-value="$emit('select', $event)"
    >
      <el-radio value="对" border>对</el-radio>
      <el-radio value="错" border>错</el-radio>
    </el-radio-group>

    <div v-else-if="question.type === 'short'" class="short-area">
      <el-input
        :model-value="selected"
        type="textarea"
        :rows="4"
        placeholder="请输入你的答案"
        :disabled="showResult"
        @update:model-value="$emit('select', $event)"
      />
    </div>

    <div v-if="showResult" class="result">
      <p v-if="gradedBy === 'ai'" class="ai-grade">
        <strong>AI 阅卷</strong>
        <el-tag size="small" :type="aiCorrectTag" effect="light" round>
          {{ aiScore != null ? `${aiScore} 分` : (aiCorrectLabel) }}
        </el-tag>
      </p>
      <p v-if="aiFeedback" class="ai-feedback">
        <strong>评语</strong>{{ aiFeedback }}
      </p>
      <p v-if="question.type !== 'short'">
        <strong>正确答案</strong>
        <template v-if="question.type === 'fill'">{{ fillCorrectText }}</template>
        <template v-else>{{ displayAnswer }}</template>
      </p>
      <p v-else><strong>参考答案</strong><RichTextViewer v-if="isRichContent(question.answer)" :content="question.answer" /><template v-else>{{ question.answer }}</template></p>
      <p v-if="question.analysis">
        <strong>解析</strong>
        <RichTextViewer v-if="isRichContent(question.analysis)" :content="question.analysis" />
        <template v-else>{{ question.analysis }}</template>
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import RichTextViewer from '@/components/RichTextViewer.vue'
import { isTiptapJson, parseFillAnswer } from '@/utils/tiptap'

const props = defineProps({
  question: { type: Object, required: true },
  selected: { type: String, default: '' },
  showResult: { type: Boolean, default: false },
  gradedBy: { type: String, default: '' },
  aiFeedback: { type: String, default: '' },
  aiScore: { type: Number, default: null },
})

const emit = defineEmits(['select'])

const typeMap = { single: '单选', multiple: '多选', judge: '判断', fill: '填空', short: '问答' }
const typeLabel = computed(() => typeMap[props.question.type] || props.question.type)
const showOptions = computed(() => ['single', 'multiple'].includes(props.question.type))
const isRichStem = computed(() => isTiptapJson(props.question.stem))
const fillAnswerJson = computed(() => {
  if (props.question.type !== 'fill') return '{}'
  if (props.selected?.startsWith('{')) return props.selected
  return '{}'
})

const fillCorrectText = computed(() => {
  const p = parseFillAnswer(props.question.answer)
  return p.blanks.map((b, i) => `${b.label || `填空${b.index || i + 1}`}: ${b.answer}`).join('； ')
})

const aiCorrectLabel = computed(() => {
  if (props.aiScore != null) return props.aiScore >= 60 ? '判定正确' : '判定错误'
  return '已阅卷'
})

const aiCorrectTag = computed(() => {
  if (props.aiScore == null) return 'info'
  return props.aiScore >= 60 ? 'success' : 'danger'
})

const displayAnswer = computed(() => {
  const opts = props.question.options || []
  const fromFlags = opts.filter((o) => o.is_correct).map((o) => o.label)
  if (fromFlags.length) return fromFlags.join(',')
  return props.question.answer
})

function isRichContent(c) {
  return isTiptapJson(c)
}

function selectedSet() {
  return new Set(
    String(props.selected || '')
      .split(/[,，]/)
      .map((s) => s.trim().toUpperCase())
      .filter(Boolean)
  )
}

function correctSet() {
  const opts = props.question.options || []
  const fromFlags = opts.filter((o) => o.is_correct).map((o) => String(o.label).toUpperCase())
  if (fromFlags.length) return new Set(fromFlags)
  return new Set(
    String(props.question.answer || '')
      .split(/[,，]/)
      .map((s) => s.trim().toUpperCase())
      .filter(Boolean)
  )
}

function isCorrectOption(label) {
  return correctSet().has(String(label).toUpperCase())
}

function optionClass(label) {
  const sel = selectedSet()
  const up = String(label).toUpperCase()
  const picked = sel.has(up)
  return {
    selected: picked,
    correct: props.showResult && isCorrectOption(label),
    wrong: props.showResult && picked && !isCorrectOption(label),
  }
}

function onOptionClick(label) {
  if (props.showResult) return
  if (props.question.type === 'multiple') {
    const set = selectedSet()
    const up = String(label).toUpperCase()
    if (set.has(up)) set.delete(up)
    else set.add(up)
    emit('select', [...set].sort().join(','))
  } else {
    emit('select', label)
  }
}

function onFillUpdate(json) {
  emit('select', json)
}
</script>

<style scoped>
.question-render {
  padding: 4px 0;
}
.meta {
  margin-bottom: 16px;
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}
.cat {
  color: var(--app-text-muted);
  font-size: 13px;
}
.stem {
  font-size: 17px;
  line-height: 1.65;
  margin-bottom: 20px;
  color: var(--app-text);
}
.options {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.option {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 16px;
  border: 1px solid var(--app-border);
  border-radius: var(--app-radius-sm);
  cursor: pointer;
  background: var(--app-surface);
  transition: border-color var(--app-transition), background var(--app-transition);
}
.option:hover {
  border-color: #b8ebe4;
  background: var(--app-accent-muted);
}
.option.selected {
  border-color: var(--app-accent);
  background: var(--app-accent-soft);
}
.option.correct {
  border-color: #16a34a;
  background: #f0fdf4;
}
.option.wrong {
  border-color: #dc2626;
  background: #fef2f2;
}
.opt-label {
  flex-shrink: 0;
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--app-bg);
  font-weight: 600;
  font-size: 13px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.option.selected .opt-label {
  background: var(--app-accent);
  color: #fff;
}
.opt-content {
  flex: 1;
  line-height: 1.5;
  padding-top: 3px;
}
.short-area {
  margin-top: 8px;
}
.result {
  margin-top: 20px;
  padding: 16px 18px;
  background: #f8fafb;
  border: 1px solid var(--app-border);
  border-left: 3px solid var(--app-accent);
  border-radius: var(--app-radius-sm);
}
.result p {
  margin: 0 0 8px;
  line-height: 1.6;
}
.result strong {
  margin-right: 8px;
}
.ai-grade {
  display: flex;
  align-items: center;
  gap: 8px;
}
.ai-feedback {
  color: var(--app-text-secondary);
}
</style>
