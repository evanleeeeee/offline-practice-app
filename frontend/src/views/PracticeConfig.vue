<template>
  <el-card style="max-width: 600px">
    <el-form label-width="100px">
      <el-form-item label="科目">
        <el-select v-model="form.subject_id" clearable>
          <el-option v-for="s in subjects" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="题型">
        <el-select v-model="form.type" clearable>
          <el-option v-for="t in types" :key="t.value" :label="t.label" :value="t.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="难度">
        <el-select v-model="form.difficulty" clearable>
          <el-option v-for="d in [1,2,3]" :key="d" :label="['简单','中等','困难'][d-1]" :value="d" />
        </el-select>
      </el-form-item>
      <el-form-item label="题数"><el-input-number v-model="form.count" :min="1" :max="200" /></el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="start">开始刷题</el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSubjects, startPractice } from '@/api'

const router = useRouter()
const subjects = ref([])
const loading = ref(false)
const form = reactive({ subject_id: null, type: null, difficulty: null, count: 10 })
const types = [
  { value: 'single', label: '单选' }, { value: 'multiple', label: '多选' },
  { value: 'judge', label: '判断' }, { value: 'fill', label: '填空' },
  { value: 'short', label: '问答' },
]

async function start() {
  loading.value = true
  try {
    const { data } = await startPractice(form)
    if (!data.questions.length) {
      ElMessage.warning('没有符合条件的题目')
      return
    }
    sessionStorage.setItem(`practice_${data.session.id}`, JSON.stringify(data.questions))
    router.push(`/practice/${data.session.id}`)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  const { data } = await getSubjects()
  subjects.value = data
})
</script>
