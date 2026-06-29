<template>
  <el-card class="practice-config-card">
    <el-alert
      type="info"
      :closable="false"
      show-icon
      class="practice-tip"
      title="自由刷题仅包含单选、多选、判断题，提交后系统自动判分。"
    />
    <el-form label-width="100px">
      <el-form-item label="科目">
        <el-select v-model="form.subject_id" clearable placeholder="全部科目" style="width: 100%">
          <el-option v-for="s in subjects" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="难度">
        <el-select v-model="form.difficulty" clearable placeholder="全部难度" style="width: 100%">
          <el-option v-for="d in [1,2,3]" :key="d" :label="['简单','中等','困难'][d-1]" :value="d" />
        </el-select>
      </el-form-item>
      <el-form-item label="题数">
        <el-input-number v-model="form.count" :min="1" :max="200" />
      </el-form-item>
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
const form = reactive({ subject_id: null, difficulty: null, count: 10 })

async function start() {
  loading.value = true
  try {
    const { data } = await startPractice(form)
    if (!data.questions.length) {
      ElMessage.warning('没有符合条件的客观题（单选/多选/判断）')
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

<style scoped>
.practice-config-card {
  max-width: 600px;
  border: 1px solid var(--app-border);
}

.practice-tip {
  margin-bottom: 20px;
}
</style>
