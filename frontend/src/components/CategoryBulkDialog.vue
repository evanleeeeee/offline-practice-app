<template>
  <el-dialog
    v-model="visible"
    title="批量添加章节"
    width="720px"
    destroy-on-close
    @closed="onClosed"
  >
    <el-alert type="info" :closable="false" show-icon class="bulk-tip">
      <template #title>
        每行一条；支持<strong>路径</strong>（代数/方程）、<strong>缩进</strong>（2 空格一级）、<strong>编号</strong>（1.1 小节）。先点「识别预览」确认树形结构后再添加。
      </template>
    </el-alert>

    <el-form label-width="88px" class="bulk-form">
      <el-form-item label="识别方式">
        <el-radio-group v-model="format" @change="clearPreview">
          <el-radio value="auto">自动识别</el-radio>
          <el-radio value="path">路径 /</el-radio>
          <el-radio value="indent">缩进</el-radio>
          <el-radio value="number">编号</el-radio>
          <el-radio value="flat">每行顶级</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="章节文本">
        <el-input
          v-model="rawText"
          type="textarea"
          :rows="11"
          :placeholder="placeholder"
          @input="clearPreview"
        />
      </el-form-item>
      <el-form-item label="">
        <el-button type="primary" plain :disabled="!rawText.trim()" @click="runParse">
          识别预览
        </el-button>
        <span v-if="parseResult" class="format-hint">
          当前按「{{ parseResult.formatLabel }}」解析
        </span>
      </el-form-item>
    </el-form>

    <div v-if="parseResult" class="preview-panel">
      <div v-if="parseResult.warnings.length" class="warn-list">
        <el-alert
          v-for="(w, i) in parseResult.warnings"
          :key="i"
          type="warning"
          :title="w"
          :closable="false"
          show-icon
        />
      </div>

      <div v-if="parseResult.preview.length" class="preview-stats">
        <el-tag type="success" effect="plain">将新增 {{ parseResult.stats.newCount }} 个</el-tag>
        <el-tag v-if="parseResult.stats.existsCount" type="info" effect="plain">
          已存在跳过 {{ parseResult.stats.existsCount }} 个
        </el-tag>
        <el-tag effect="plain">共 {{ parseResult.stats.parseTotal }} 节点 · 最深 {{ parseResult.stats.maxDepth }} 级</el-tag>
      </div>

      <div v-if="parseResult.preview.length" class="preview-tree-wrap">
        <div class="preview-tree-title">预览结构</div>
        <el-tree
          :data="parseResult.preview"
          :props="{ label: 'name', children: 'children' }"
          default-expand-all
        >
          <template #default="{ data }">
            <span class="preview-node">
              <span>{{ data.name }}</span>
              <el-tag v-if="data.status === 'new'" size="small" type="success" effect="light">新增</el-tag>
              <el-tag v-else size="small" type="info" effect="light">已存在</el-tag>
            </span>
          </template>
        </el-tree>
      </div>

      <el-empty v-else description="未识别到章节，请检查输入格式" />
    </div>

    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button
        type="primary"
        :loading="submitting"
        :disabled="!parseResult?.canSubmit"
        @click="submit"
      >
        确认添加{{ parseResult?.stats.newCount ? `（${parseResult.stats.newCount} 个）` : '' }}
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { createCategory } from '@/api'
import {
  applyBulkCategories,
  bulkCategoryPlaceholder,
  parseBulkCategories,
} from '@/utils/categoryBulkParser'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  subjectId: { type: Number, default: null },
  existingTree: { type: Array, default: () => [] },
})

const emit = defineEmits(['update:modelValue', 'success'])

const visible = ref(false)
const rawText = ref('')
const format = ref('auto')
const parseResult = ref(null)
const submitting = ref(false)
const placeholder = bulkCategoryPlaceholder

watch(
  () => props.modelValue,
  (v) => {
    visible.value = v
    if (v) {
      rawText.value = ''
      format.value = 'auto'
      parseResult.value = null
    }
  },
  { immediate: true }
)

watch(visible, (v) => emit('update:modelValue', v))

function clearPreview() {
  parseResult.value = null
}

function onClosed() {
  clearPreview()
}

function runParse() {
  if (!rawText.value.trim()) {
    ElMessage.warning('请先输入章节文本')
    return
  }
  parseResult.value = parseBulkCategories(rawText.value, format.value, props.existingTree)
  if (parseResult.value.preview.length && parseResult.value.stats.newCount === 0) {
    ElMessage.info('识别完成：全部章节已存在，无需添加')
  } else if (parseResult.value.warnings.length) {
    ElMessage.warning(parseResult.value.warnings[0])
  } else if (parseResult.value.preview.length) {
    ElMessage.success(`已识别 ${parseResult.value.stats.parseTotal} 个节点，将新增 ${parseResult.value.stats.newCount} 个`)
  }
}

async function submit() {
  if (!props.subjectId) {
    ElMessage.warning('请先选择科目')
    return
  }
  if (!parseResult.value?.canSubmit) {
    runParse()
    if (!parseResult.value?.canSubmit) return
  }
  submitting.value = true
  try {
    const { created, skipped } = await applyBulkCategories(
      props.subjectId,
      parseResult.value.preview,
      props.existingTree,
      createCategory
    )
    ElMessage.success(`已添加 ${created} 个章节${skipped ? `，跳过 ${skipped} 个已存在` : ''}`)
    visible.value = false
    emit('success')
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || e.message || '批量添加失败')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.bulk-tip {
  margin-bottom: 16px;
}

.bulk-tip strong {
  font-weight: 600;
}

.bulk-form {
  margin-top: 8px;
}

.format-hint {
  margin-left: 12px;
  font-size: 13px;
  color: var(--app-text-muted, #64748b);
}

.preview-panel {
  margin-top: 8px;
  padding-top: 16px;
  border-top: 1px solid var(--app-border, #e5e7eb);
}

.warn-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.preview-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.preview-tree-wrap {
  max-height: 280px;
  overflow: auto;
  padding: 12px 14px;
  background: #f8fafb;
  border: 1px solid var(--app-border, #e5e7eb);
  border-radius: 8px;
}

.preview-tree-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--app-text-secondary, #475569);
  margin-bottom: 10px;
}

.preview-node {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
