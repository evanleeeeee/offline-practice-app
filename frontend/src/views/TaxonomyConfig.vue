<template>
  <div class="page-panel taxonomy-page">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card shadow="never" class="panel">
          <template #header>
            <div class="panel-head">
              <span>科目</span>
              <el-button type="primary" link @click="openSubjectDialog()">+ 新增</el-button>
            </div>
          </template>
          <el-menu
            :default-active="String(activeSubjectId || '')"
            class="subject-menu"
            @select="onSelectSubject"
          >
            <el-menu-item v-for="s in subjects" :key="s.id" :index="String(s.id)">
              <div class="subject-item">
                <span class="subject-name">{{ s.name }}</span>
                <el-tag size="small" type="info" effect="plain">{{ s.question_count }} 题</el-tag>
                <span class="subject-actions" @click.stop>
                  <el-button link type="primary" size="small" @click="openSubjectDialog(s)">编辑</el-button>
                  <el-button link type="danger" size="small" @click="removeSubject(s)">删除</el-button>
                </span>
              </div>
            </el-menu-item>
          </el-menu>
          <div v-if="!subjects.length" class="empty-hint">暂无科目，点击上方新增或初始化默认科目</div>
          <el-button v-if="!subjects.length" class="seed-btn" @click="seedDefaults">初始化默认四科目</el-button>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card shadow="never" class="panel">
          <template #header>
            <div class="panel-head">
              <span>{{ activeSubject?.name || '章节' }} — 章节树</span>
              <div class="panel-actions">
                <el-button
                  type="primary"
                  link
                  :disabled="!activeSubjectId"
                  @click="openCategoryDialog(null)"
                >
                  + 顶级章节
                </el-button>
                <el-button
                  type="primary"
                  link
                  :disabled="!activeSubjectId"
                  @click="bulkDialogOpen = true"
                >
                  批量添加
                </el-button>
              </div>
            </div>
          </template>
          <el-tree
            v-if="categoryTree.length"
            :data="categoryTree"
            node-key="id"
            default-expand-all
            :props="{ label: 'name', children: 'children' }"
            highlight-current
          >
            <template #default="{ data }">
              <div class="tree-node">
                <span class="tree-name">{{ data.name }}</span>
                <el-tag v-if="data.question_count" size="small" type="warning" effect="plain">
                  {{ data.question_count }} 题
                </el-tag>
                <span class="tree-actions">
                  <el-button link type="primary" size="small" @click.stop="openCategoryDialog(data.id)">
                    子章节
                  </el-button>
                  <el-button link size="small" @click.stop="renameCategory(data)">重命名</el-button>
                  <el-button link type="danger" size="small" @click.stop="removeCategory(data)">删除</el-button>
                </span>
              </div>
            </template>
          </el-tree>
          <el-empty v-else-if="activeSubjectId" description="暂无章节，请添加顶级章节" />
          <el-empty v-else description="请先选择左侧科目" />
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="subjectDialog" :title="subjectForm.id ? '编辑科目' : '新增科目'" width="400px">
      <el-form label-width="80px" @submit.prevent="saveSubject">
        <el-form-item label="名称" required>
          <el-input v-model="subjectForm.name" maxlength="64" placeholder="科目名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="subjectDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveSubject">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="categoryDialog" :title="categoryParentId ? '新增子章节' : '新增顶级章节'" width="400px">
      <el-form label-width="80px" @submit.prevent="saveCategory">
        <el-form-item label="名称" required>
          <el-input v-model="categoryForm.name" maxlength="128" placeholder="章节名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="categoryDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveCategory">保存</el-button>
      </template>
    </el-dialog>

    <CategoryBulkDialog
      v-model="bulkDialogOpen"
      :subject-id="activeSubjectId"
      :existing-tree="categoryTree"
      @success="onBulkSuccess"
    />
  </div>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import CategoryBulkDialog from '@/components/CategoryBulkDialog.vue'
import {
  createCategory,
  createSubject,
  deleteCategory,
  deleteSubject,
  getCategories,
  getSubjects,
  seedDefaultSubjects,
  updateCategory,
  updateSubject,
} from '@/api'

const subjects = ref([])
const activeSubjectId = ref(null)
const categoryTree = ref([])
const saving = ref(false)

const subjectDialog = ref(false)
const subjectForm = ref({ id: null, name: '' })
const categoryDialog = ref(false)
const categoryForm = ref({ name: '' })
const categoryParentId = ref(null)
const bulkDialogOpen = ref(false)

const activeSubject = computed(() => subjects.value.find((s) => s.id === activeSubjectId.value))

function apiError(e, fallback = '操作失败') {
  return e.response?.data?.detail || e.message || fallback
}

async function loadSubjects(keepSelection = true) {
  const prev = activeSubjectId.value
  const { data } = await getSubjects()
  subjects.value = data
  if (!data.length) {
    activeSubjectId.value = null
    categoryTree.value = []
    return
  }
  if (keepSelection && prev && data.some((s) => s.id === prev)) {
    activeSubjectId.value = prev
  } else {
    activeSubjectId.value = data[0].id
  }
  await loadCategories()
}

async function loadCategories() {
  if (!activeSubjectId.value) {
    categoryTree.value = []
    return
  }
  try {
    const { data } = await getCategories(activeSubjectId.value)
    categoryTree.value = data
  } catch (e) {
    categoryTree.value = []
    throw e
  }
}

function onSelectSubject(id) {
  activeSubjectId.value = Number(id)
  loadCategories()
}

function openSubjectDialog(subject = null) {
  subjectForm.value = subject ? { id: subject.id, name: subject.name } : { id: null, name: '' }
  subjectDialog.value = true
}

async function saveSubject() {
  const name = subjectForm.value.name?.trim()
  if (!name) return ElMessage.warning('请输入科目名称')
  saving.value = true
  try {
    if (subjectForm.value.id) {
      await updateSubject(subjectForm.value.id, { name })
      ElMessage.success('科目已更新')
    } else {
      await createSubject({ name })
      ElMessage.success('科目已创建')
    }
    subjectDialog.value = false
    await loadSubjects()
  } catch (e) {
    ElMessage.error(apiError(e))
  } finally {
    saving.value = false
  }
}

async function removeSubject(subject) {
  try {
    await ElMessageBox.confirm(
      `确定删除科目「${subject.name}」？其下所有章节将一并删除（无题目时）。`,
      '删除确认',
      { type: 'warning' }
    )
  } catch {
    return
  }
  try {
    await deleteSubject(subject.id)
    ElMessage.success('科目已删除')
    if (activeSubjectId.value === subject.id) activeSubjectId.value = null
    await loadSubjects(false)
  } catch (e) {
    ElMessage.error(apiError(e))
  }
}

async function seedDefaults() {
  try {
    const { data } = await seedDefaultSubjects()
    ElMessage.success(`已创建：${data.created.join('、') || '无'}；已存在：${data.skipped.join('、') || '无'}`)
    await loadSubjects(false)
  } catch (e) {
    ElMessage.error(apiError(e))
  }
}

function openCategoryDialog(parentId) {
  categoryParentId.value = parentId
  categoryForm.value = { name: '' }
  categoryDialog.value = true
}

async function saveCategory() {
  const name = categoryForm.value.name?.trim()
  if (!name) return ElMessage.warning('请输入章节名称')
  if (!activeSubjectId.value) return ElMessage.warning('请先选择科目')
  saving.value = true
  try {
    await createCategory({
      subject_id: activeSubjectId.value,
      parent_id: categoryParentId.value,
      name,
    })
    categoryDialog.value = false
    await loadCategories()
    await loadSubjects()
    ElMessage.success('章节已添加')
  } catch (e) {
    ElMessage.error(apiError(e, '章节添加失败'))
  } finally {
    saving.value = false
  }
}

async function renameCategory(node) {
  let value = null
  try {
    const res = await ElMessageBox.prompt('新的章节名称', '重命名', {
      inputValue: node.name,
      confirmButtonText: '保存',
    })
    value = res.value
  } catch {
    return
  }
  if (!value?.trim()) return
  try {
    await updateCategory(node.id, { name: value.trim() })
    ElMessage.success('已重命名')
    await loadCategories()
  } catch (e) {
    ElMessage.error(apiError(e))
  }
}

async function removeCategory(node) {
  try {
    await ElMessageBox.confirm(`确定删除章节「${node.name}」？其子章节将一并删除。`, '删除确认', {
      type: 'warning',
    })
  } catch {
    return
  }
  try {
    await deleteCategory(node.id)
    ElMessage.success('已删除')
    await loadCategories()
    await loadSubjects()
  } catch (e) {
    ElMessage.error(apiError(e))
  }
}

async function onBulkSuccess() {
  await loadCategories()
  await loadSubjects()
}

onMounted(() => loadSubjects(false))
</script>

<style scoped>
.taxonomy-page {
  width: 100%;
}

.panel {
  min-height: 420px;
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.panel-actions {
  display: flex;
  align-items: center;
  gap: 4px;
}

.subject-menu {
  border: none;
}

.subject-menu :deep(.el-menu-item) {
  height: auto;
  min-height: 44px;
  line-height: 1.4;
  padding-top: 8px;
  padding-bottom: 8px;
}

.subject-item {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  flex-wrap: wrap;
}

.subject-name {
  flex: 1;
  min-width: 0;
}

.subject-actions {
  margin-left: auto;
  opacity: 0;
  transition: opacity 0.15s;
}

.subject-menu :deep(.el-menu-item:hover) .subject-actions,
.subject-menu :deep(.el-menu-item.is-active) .subject-actions {
  opacity: 1;
}

.empty-hint {
  color: var(--app-text-muted, #888);
  font-size: 13px;
  margin: 12px 0;
}

.seed-btn {
  width: 100%;
}

.tree-node {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  padding-right: 8px;
  min-width: 0;
}

.tree-name {
  flex-shrink: 0;
}

.tree-actions {
  margin-left: auto;
  opacity: 0;
  transition: opacity 0.15s;
  flex-shrink: 0;
}

.tree-node:hover .tree-actions {
  opacity: 1;
}
</style>
