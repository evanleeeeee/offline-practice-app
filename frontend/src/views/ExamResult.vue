<template>
  <el-card v-loading="loading">
    <el-result icon="success" :title="`得分 ${record.score} 分`" :sub-title="`正确 ${record.correct_count} / ${record.total_count}`">
      <template #extra>
        <el-button type="primary" @click="$router.push('/exams')">返回</el-button>
        <el-button @click="$router.push('/wrong-book')">查看错题本</el-button>
      </template>
    </el-result>
    <el-table :data="wrongItems" v-if="wrongItems.length">
      <el-table-column label="题干" prop="question.stem" show-overflow-tooltip />
      <el-table-column label="你的答案" prop="user_answer" width="120" />
      <el-table-column label="正确答案" width="120">
        <template #default="{ row }">{{ row.question?.answer }}</template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getExam } from '@/api'

const route = useRoute()
const loading = ref(true)
const record = ref({ score: 0, correct_count: 0, total_count: 0 })
const answers = ref([])

const wrongItems = computed(() => answers.value.filter((a) => a.is_correct === false))

onMounted(async () => {
  const { data } = await getExam(route.params.recordId)
  record.value = data.record
  answers.value = data.answers
  loading.value = false
})
</script>
