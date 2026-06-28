<template>
  <div v-if="current" class="page-panel practice-panel">
      <div class="top">
        <span class="progress-pill">第 {{ index + 1 }} / {{ questions.length }} 题</span>
        <span class="score-pill">正确 {{ correctCount }}</span>
      </div>
      <QuestionRenderer :question="current" :selected="selected" :show-result="showResult" @select="onSelect" />
      <div class="actions">
        <el-button v-if="!showResult" type="primary" :disabled="!canSubmit" @click="submit">提交</el-button>
        <el-button v-else type="primary" @click="next">下一题</el-button>
      </div>
  </div>
  <el-result v-else icon="success" title="练习完成" :sub-title="`共 ${questions.length} 题，正确 ${correctCount} 题`">
    <template #extra>
      <el-button type="primary" @click="$router.push('/practice')">再来一组</el-button>
      <el-button @click="$router.push('/')">返回首页</el-button>
    </template>
  </el-result>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { submitPracticeAnswer } from '@/api'
import QuestionRenderer from '@/components/QuestionRenderer.vue'
import { collectFillBlankNodes } from '@/utils/tiptap'

const route = useRoute()
const sessionId = route.params.sessionId
const questions = ref([])
const index = ref(0)
const selected = ref('')
const showResult = ref(false)
const correctCount = ref(0)
const current = computed(() => questions.value[index.value])

const canSubmit = computed(() => {
  const q = current.value
  const sel = selected.value
  if (!q || !sel) return false
  if (q.type === 'fill') {
    try {
      const values = JSON.parse(sel)
      const blanks = collectFillBlankNodes(q.stem)
      return blanks.length > 0 && blanks.every((b) => String(values[b.id] || '').trim())
    } catch {
      return false
    }
  }
  if (q.type === 'short') return String(sel).trim().length > 0
  return !!sel
})

function onSelect(val) {
  if (!showResult.value) selected.value = val
}

async function submit() {
  const { data } = await submitPracticeAnswer(sessionId, { question_id: current.value.id, user_answer: selected.value })
  showResult.value = true
  if (data.is_correct === null) {
    ElMessage.info('已提交，请对照参考答案')
  } else if (data.is_correct) {
    correctCount.value++
    ElMessage.success('回答正确')
  } else {
    ElMessage.error('回答错误')
  }
}

function next() {
  if (index.value < questions.value.length - 1) {
    index.value++
    selected.value = ''
    showResult.value = false
  } else {
    index.value++
  }
}

function onKey(e) {
  if (showResult.value && e.key === 'Enter') next()
  if (!showResult.value && ['1','2','3','4'].includes(e.key) && current.value?.options?.[Number(e.key)-1]) {
    onSelect(current.value.options[Number(e.key)-1].label)
  }
}

onMounted(() => {
  const raw = sessionStorage.getItem(`practice_${sessionId}`)
  questions.value = raw ? JSON.parse(raw) : []
  window.addEventListener('keydown', onKey)
})
onUnmounted(() => window.removeEventListener('keydown', onKey))
</script>

<style scoped>
.top { display: flex; gap: 10px; margin-bottom: 20px; }
.progress-pill, .score-pill {
  font-size: 13px;
  font-weight: 500;
  padding: 6px 12px;
  border-radius: 999px;
  background: var(--app-bg);
  color: var(--app-text-secondary);
  border: 1px solid var(--app-border);
}
.score-pill { color: var(--app-accent); background: var(--app-accent-muted); border-color: transparent; }
.actions { margin-top: 24px; display: flex; gap: 10px; }
</style>
