<template>
  <el-card>
    <el-steps :active="step" finish-status="success" style="margin-bottom: 24px">
      <el-step title="上传文件" /><el-step title="预览校验" /><el-step title="确认导入" />
    </el-steps>
    <div v-if="step === 0">
      <el-button type="primary" @click="downloadTpl">下载 Excel 模板</el-button>
      <el-upload drag :auto-upload="false" :limit="1" :on-change="onFile" accept=".xlsx,.xls" style="margin-top: 16px">
        <el-icon><Upload /></el-icon>
        <div>拖拽或点击上传 Excel</div>
      </el-upload>
    </div>
    <div v-if="step === 1">
      <el-alert :title="`共 ${preview.summary.total} 行，有效 ${preview.summary.valid_count}，无效 ${preview.summary.invalid_count}`" type="info" show-icon />
      <h4>有效数据预览</h4>
      <el-table :data="preview.valid_rows.slice(0, 20)" max-height="300" size="small">
        <el-table-column prop="row_number" label="行" width="60" />
        <el-table-column prop="subject" label="科目" width="80" />
        <el-table-column prop="category_path" label="章节" width="140" />
        <el-table-column prop="type" label="题型" width="80" />
        <el-table-column prop="stem" label="题干" show-overflow-tooltip />
      </el-table>
      <h4 v-if="preview.invalid_rows.length">无效数据</h4>
      <el-table v-if="preview.invalid_rows.length" :data="preview.invalid_rows" max-height="200" size="small">
        <el-table-column prop="row_number" label="行" width="60" />
        <el-table-column prop="stem" label="题干" />
        <el-table-column label="错误">
          <template #default="{ row }">{{ row.errors.join('; ') }}</template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 16px">
        <el-button @click="step = 0">上一步</el-button>
        <el-button type="primary" :disabled="!preview.valid_rows.length" @click="confirm">确认导入 {{ preview.valid_rows.length }} 题</el-button>
      </div>
    </div>
    <el-result v-if="step === 2" icon="success" title="导入完成" :sub-title="`成功导入 ${result.imported_count} 题`">
      <template #extra>
        <el-button type="primary" @click="$router.push('/questions')">查看题库</el-button>
      </template>
    </el-result>
  </el-card>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { confirmImport, downloadTemplate, previewImport } from '@/api'

const step = ref(0)
const preview = ref({ valid_rows: [], invalid_rows: [], summary: {} })
const result = ref({})

async function downloadTpl() {
  const { data } = await downloadTemplate()
  const url = URL.createObjectURL(data)
  const a = document.createElement('a')
  a.href = url
  a.download = 'import_template.xlsx'
  a.click()
}

async function onFile(file) {
  try {
    const { data } = await previewImport(file.raw)
    preview.value = data
    step.value = 1
  } catch {
    ElMessage.error('解析失败，请检查文件格式')
  }
}

async function confirm() {
  const { data } = await confirmImport(preview.value.valid_rows)
  result.value = data
  step.value = 2
  ElMessage.success(`已导入 ${data.imported_count} 题`)
}
</script>
