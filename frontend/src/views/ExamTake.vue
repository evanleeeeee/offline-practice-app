<template>
  <div v-if="questions.length">
    <el-card>
      <div class="top">
        <span>剩余 {{ remainText }}</span>
        <span>第 {{ currentIndex + 1 }} / {{ questions.length }}</span>
      </div>
      <QuestionRenderer :question="current" :selected="answers[current.id] || ''" @select="(v) => answers[current.id] = v" />
      <div class="sheet">
        <el-button
          v-for="(q, i) in questions"
          :key="q.id"
          size="small"
          :type="sheetType(q.id, i)"
          @click="currentIndex = i"
        >{{ i + 1 }}</el-button>
      </div>
      <div class="actions">
        <el-button @click="currentIndex = Math.max(0, currentIndex - 1)">上一题</el-button>
        <el-button @click="currentIndex = Math.min(questions.length - 1, currentIndex + 1)">下一题</el-button>
        <el-button type="warning" @click="toggleMark">{{ marked[current.id] ? '取消标记' : '标记' }}</el-button>
        <el-button type="primary" @click="submit">交卷</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { submitExam } from '@/api'
import QuestionRenderer from '@/components/QuestionRenderer.vue'

const route = useRoute()
const router = useRouter()
const recordId = route.params.recordId
const questions = ref([])
const settings = ref({})
const currentIndex = ref(0)
const answers = reactive({})
const marked = reactive({})
const remainSec = ref(0)
let timer = null

const current = computed(() => questions.value[currentIndex.value] || {})
const remainText = computed(() => {
  const m = Math.floor(remainSec.value / 60)
  const s = remainSec.value % 60
  return `${m}:${String(s).padStart(2, '0')}`
})

function sheetType(id, i) {
  if (i === currentIndex.value) return 'primary'
  if (marked[id]) return 'warning'
  if (answers[id]) return 'success'
  return 'default'
}

function toggleMark() {
  marked[current.value.id] = !marked[current.value.id]
}

async function submit() {
  await ElMessageBox.confirm('确定交卷？', '提示')
  clearInterval(timer)
  const payload = questions.value.map((q) => ({
    question_id: q.id,
    user_answer: answers[q.id] || '',
    is_marked: !!marked[q.id],
  }))
  await submitExam(recordId, { answers: payload })
  router.push(`/exams/${recordId}/result`)
}

onMounted(() => {
  const raw = sessionStorage.getItem(`exam_${recordId}`)
  if (raw) {
    const data = JSON.parse(raw)
    questions.value = data.questions
    settings.value = data.settings?.settings || {}
  }
  remainSec.value = (settings.value.duration_minutes || 60) * 60
  timer = setInterval(() => {
    if (remainSec.value > 0) remainSec.value--
    else submit()
  }, 1000)
})
onUnmounted(() => clearInterval(timer))
</script>

<style scoped>
.top { display: flex; justify-content: space-between; margin-bottom: 16px; font-weight: 500; }
.sheet { display: flex; flex-wrap: wrap; gap: 6px; margin: 16px 0; }
.actions { display: flex; gap: 8px; }
</style>
