<template>
  <div>
    <el-card style="margin-bottom: 16px">
      <h3>开始新考试</h3>
      <el-form inline>
        <el-form-item label="名称"><el-input v-model="form.title" placeholder="模拟考试" /></el-form-item>
        <el-form-item label="科目">
          <el-select v-model="form.subject_id" clearable>
            <el-option v-for="s in subjects" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="题数"><el-input-number v-model="form.count" :min="1" :max="200" /></el-form-item>
        <el-form-item label="时长(分)"><el-input-number v-model="form.duration_minutes" :min="1" /></el-form-item>
        <el-form-item><el-button type="primary" @click="start">开始考试</el-button></el-form-item>
      </el-form>
    </el-card>
    <el-card>
      <h3>考试历史</h3>
      <el-table :data="records">
        <el-table-column prop="title" label="名称" />
        <el-table-column prop="score" label="得分" width="80" />
        <el-table-column prop="correct_count" label="正确" width="80" />
        <el-table-column prop="total_count" label="总题" width="80" />
        <el-table-column prop="started_at" label="开始时间" width="180" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button link @click="$router.push(`/exams/${row.id}/result`)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSubjects, listExams, startExam } from '@/api'

const router = useRouter()
const subjects = ref([])
const records = ref([])
const form = reactive({ title: '模拟考试', subject_id: null, count: 20, duration_minutes: 60 })

async function start() {
  const { data } = await startExam({
    title: form.title,
    duration_minutes: form.duration_minutes,
    allow_review: true,
    random_rules: { subject_id: form.subject_id, count: form.count },
  })
  if (!data.questions.length) {
    ElMessage.warning('没有符合条件的题目')
    return
  }
  sessionStorage.setItem(`exam_${data.record.id}`, JSON.stringify({ questions: data.questions, settings: data.record }))
  router.push(`/exams/${data.record.id}/take`)
}

onMounted(async () => {
  const [s, e] = await Promise.all([getSubjects(), listExams()])
  subjects.value = s.data
  records.value = e.data
})
</script>
