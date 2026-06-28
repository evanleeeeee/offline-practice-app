<template>
  <el-card>
    <el-table :data="items" v-loading="loading">
      <el-table-column label="题干" show-overflow-tooltip>
        <template #default="{ row }">{{ row.question?.stem }}</template>
      </el-table-column>
      <el-table-column prop="wrong_count" label="错误次数" width="100" />
      <el-table-column prop="last_wrong_at" label="最近错误" width="180" />
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button link type="success" @click="master(row.id)">已掌握</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getWrongBook, markMastered } from '@/api'

const items = ref([])
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const { data } = await getWrongBook({ mastered: false })
    items.value = data.items
  } finally {
    loading.value = false
  }
}

async function master(id) {
  await markMastered(id)
  ElMessage.success('已标记掌握')
  load()
}

onMounted(load)
</script>
