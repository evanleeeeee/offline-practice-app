<template>
  <div class="page-panel">
      <div class="toolbar">
        <el-select v-model="filters.subject_id" placeholder="科目" clearable style="width: 120px" @change="onSubjectChange">
          <el-option v-for="s in subjects" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
        <el-select v-model="filters.qtype" placeholder="题型" clearable style="width: 120px">
          <el-option v-for="t in types" :key="t.value" :label="t.label" :value="t.value" />
        </el-select>
        <el-select v-model="filters.difficulty" placeholder="难度" clearable style="width: 100px">
          <el-option v-for="d in [1,2,3]" :key="d" :label="['简单','中等','困难'][d-1]" :value="d" />
        </el-select>
        <el-input v-model="filters.keyword" placeholder="搜索题干" clearable style="width: 200px" @keyup.enter="load" />
        <el-button type="primary" @click="load">搜索</el-button>
        <el-button @click="importVisible = true">导入题目</el-button>
        <el-button type="success" @click="$router.push('/questions/new')">新增题目</el-button>
      </div>
      <el-table :data="items" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column label="科目/章节" width="160">
          <template #default="{ row }">{{ row.category?.subject_name }} / {{ row.category?.name }}</template>
        </el-table-column>
        <el-table-column label="题型" width="80">
          <template #default="{ row }">{{ typeLabel(row.type) }}</template>
        </el-table-column>
        <el-table-column label="题干" min-width="300">
          <template #default="{ row }">
            <StemPreview :content="row.stem" />
          </template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="70" />
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button link type="primary" @click="$router.push(`/questions/${row.id}/edit`)">编辑</el-button>
            <el-button link type="danger" @click="onDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        class="pager"
        layout="total, prev, pager, next"
        :total="total"
        v-model:current-page="page"
        :page-size="pageSize"
        @current-change="load"
      />
      <QuestionImportDialog v-model="importVisible" @imported="load" />
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { deleteQuestion, getQuestions, getSubjects } from '@/api'
import QuestionImportDialog from '@/components/QuestionImportDialog.vue'
import StemPreview from '@/components/StemPreview.vue'

const subjects = ref([])
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const loading = ref(false)
const importVisible = ref(false)
const filters = reactive({ subject_id: null, qtype: null, difficulty: null, keyword: '' })
const types = [
  { value: 'single', label: '单选' }, { value: 'multiple', label: '多选' },
  { value: 'judge', label: '判断' }, { value: 'fill', label: '填空' },
  { value: 'short', label: '问答' },
]
const typeLabel = (t) => types.find((x) => x.value === t)?.label || t

async function load() {
  loading.value = true
  try {
    const { data } = await getQuestions({ page: page.value, page_size: pageSize, ...filters })
    items.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

function onSubjectChange() { page.value = 1; load() }

async function onDelete(id) {
  await ElMessageBox.confirm('确定删除该题目？', '提示')
  await deleteQuestion(id)
  ElMessage.success('已删除')
  load()
}

onMounted(async () => {
  const { data } = await getSubjects()
  subjects.value = data
  load()
})
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 20px; }
.pager { margin-top: 20px; justify-content: flex-end; }
</style>
