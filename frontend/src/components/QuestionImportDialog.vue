<template>
  <el-dialog
    v-model="visible"
    title="导入题目"
    width="760px"
    destroy-on-close
    :close-on-click-modal="step !== 1"
    @closed="reset"
  >
    <el-steps :active="step" finish-status="success" class="import-steps">
      <el-step title="上传文件" />
      <el-step title="预览校验" />
      <el-step title="完成" />
    </el-steps>

    <div v-if="step === 0" class="import-body">
      <el-button type="primary" @click="downloadTpl">下载 Excel 模板</el-button>
      <el-upload
        drag
        :auto-upload="false"
        :limit="1"
        :on-change="onFile"
        accept=".xlsx,.xls"
        class="import-upload"
      >
        <el-icon><Upload /></el-icon>
        <div>拖拽或点击上传 Excel</div>
      </el-upload>
    </div>

    <div v-else-if="step === 1" class="import-body">
      <el-alert
        :title="`共 ${preview.summary.total} 行，有效 ${preview.summary.valid_count}，无效 ${preview.summary.invalid_count}`"
        type="info"
        show-icon
      />
      <h4 class="import-section-title">有效数据预览</h4>
      <el-table :data="preview.valid_rows.slice(0, 20)" max-height="260" size="small">
        <el-table-column prop="row_number" label="行" width="60" />
        <el-table-column prop="subject" label="科目" width="80" />
        <el-table-column prop="category_path" label="章节" width="140" />
        <el-table-column prop="type" label="题型" width="80" />
        <el-table-column prop="stem" label="题干" show-overflow-tooltip />
      </el-table>
      <template v-if="preview.invalid_rows.length">
        <h4 class="import-section-title">无效数据</h4>
        <el-table :data="preview.invalid_rows" max-height="180" size="small">
          <el-table-column prop="row_number" label="行" width="60" />
          <el-table-column prop="stem" label="题干" />
          <el-table-column label="错误">
            <template #default="{ row }">{{ row.errors.join('; ') }}</template>
          </el-table-column>
        </el-table>
      </template>
    </div>

    <el-result
      v-else
      icon="success"
      title="导入完成"
      :sub-title="`成功导入 ${result.imported_count} 题`"
      class="import-result"
    />

    <template #footer>
      <template v-if="step === 0">
        <el-button @click="visible = false">取消</el-button>
      </template>
      <template v-else-if="step === 1">
        <el-button @click="step = 0">上一步</el-button>
        <el-button type="primary" :disabled="!preview.valid_rows.length" :loading="confirming" @click="confirm">
          确认导入 {{ preview.valid_rows.length }} 题
        </el-button>
      </template>
      <template v-else>
        <el-button type="primary" @click="finish">完成</el-button>
      </template>
    </template>
  </el-dialog>
</template>

<script setup>
import { computed, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { confirmImport, downloadTemplate, previewImport } from '@/api'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue', 'imported'])

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val),
})

const step = ref(0)
const confirming = ref(false)
const preview = ref({ valid_rows: [], invalid_rows: [], summary: {} })
const result = ref({ imported_count: 0 })

function reset() {
  step.value = 0
  confirming.value = false
  preview.value = { valid_rows: [], invalid_rows: [], summary: {} }
  result.value = { imported_count: 0 }
}

async function downloadTpl() {
  const { data } = await downloadTemplate()
  const url = URL.createObjectURL(data)
  const a = document.createElement('a')
  a.href = url
  a.download = 'import_template.xlsx'
  a.click()
  URL.revokeObjectURL(url)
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
  confirming.value = true
  try {
    const { data } = await confirmImport(preview.value.valid_rows)
    result.value = data
    step.value = 2
    ElMessage.success(`已导入 ${data.imported_count} 题`)
    emit('imported', data)
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '导入失败')
  } finally {
    confirming.value = false
  }
}

function finish() {
  visible.value = false
}
</script>

<style scoped>
.import-steps {
  margin-bottom: 20px;
}

.import-body {
  min-height: 200px;
}

.import-upload {
  margin-top: 16px;
}

.import-section-title {
  margin: 16px 0 8px;
  font-size: 14px;
  font-weight: 600;
}

.import-result {
  padding: 12px 0 0;
}
</style>
