<template>
  <div class="page-panel qform-page">
    <el-form :model="form" label-width="88px" class="qform">
      <el-form-item label="科目" required>
        <el-select v-model="subjectId" placeholder="选择科目" @change="onSubjectChange">
          <el-option v-for="s in subjects" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="章节" required>
        <el-tree-select
          v-model="form.category_id"
          :data="categoryTree"
          :props="{ label: 'label', value: 'id', children: 'children' }"
          placeholder="选择章节"
          check-strictly
          filterable
          style="width: 100%"
          :disabled="!categoryTree.length"
        />
        <div v-if="subjectId && !categoryTree.length" class="hint-warn">
          该科目下暂无章节，请先到
          <router-link to="/taxonomy">科目章节</router-link>
          配置
        </div>
      </el-form-item>
      <el-form-item label="题型" required>
        <el-select v-model="form.type" @change="onTypeChange">
          <el-option v-for="t in types" :key="t.value" :label="t.label" :value="t.value" />
        </el-select>
      </el-form-item>

      <el-form-item label="题干" required class="qform-stem">
        <RichTextEditor
          v-model="form.stem"
          placeholder="输入题干，填空题可点击「插入填空」（代码块内同样支持）"
          :enable-fill-blank="form.type === 'fill'"
          class="qform-rte"
          @fill-blanks-change="onFillBlanksChange"
        />
      </el-form-item>

      <el-form-item v-if="['single', 'multiple'].includes(form.type)" label="选项" class="qform-options">
        <div class="opt-list">
          <div v-for="(opt, i) in form.options" :key="i" class="opt-row">
            <el-input v-model="opt.label" class="opt-label-input" />
            <div class="opt-editor-wrap">
              <RichTextEditor v-model="opt.content" placeholder="选项内容" class="opt-editor qform-rte" />
              <div v-if="form.options.length > 2" class="opt-remove-wrap">
                <el-button
                  class="opt-remove"
                  type="danger"
                  text
                  circle
                  size="small"
                  title="删除此选项"
                  @click="form.options.splice(i, 1)"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
            </div>
            <div class="opt-actions">
              <el-checkbox
                :model-value="opt.is_correct"
                @change="(v) => onCorrectChange(opt, v)"
              >
                正确
              </el-checkbox>
            </div>
          </div>
        </div>
        <el-button link type="primary" @click="addOption">+ 添加选项</el-button>
      </el-form-item>

      <el-form-item v-if="form.type === 'judge'" label="正确答案">
        <el-radio-group v-model="form.answer">
          <el-radio value="对">对</el-radio>
          <el-radio value="错">错</el-radio>
        </el-radio-group>
      </el-form-item>

      <el-form-item v-if="form.type === 'fill'" label="填空答案">
        <FillAnswerFields v-model:answers="fillAnswers" :blanks="fillBlanks" />
      </el-form-item>

      <el-form-item v-if="form.type === 'short'" label="参考答案">
        <RichTextEditor v-model="form.answer" placeholder="问答参考答案" class="qform-rte" />
      </el-form-item>

      <el-form-item label="解析">
        <RichTextEditor v-model="form.analysis" placeholder="题目解析（可选）" class="qform-rte" />
      </el-form-item>

      <el-form-item label="难度">
        <el-radio-group v-model="form.difficulty">
          <el-radio :value="1">简单</el-radio>
          <el-radio :value="2">中等</el-radio>
          <el-radio :value="3">困难</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="标签">
        <el-input v-model="tagsStr" placeholder="逗号分隔" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
        <el-button @click="$router.back()">取消</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { createQuestion, getCategories, getQuestion, getSubjects, updateQuestion } from '@/api'
import { Delete } from '@element-plus/icons-vue'
import RichTextEditor from '@/components/RichTextEditor.vue'
import FillAnswerFields from '@/components/FillAnswerFields.vue'
import {
  buildFillAnswerJson,
  collectFillBlankNodes,
  plainToTiptapJson,
  parseFillAnswer,
  stripFillBlanks,
} from '@/utils/tiptap'

const route = useRoute()
const router = useRouter()
const isEdit = !!route.params.id
const subjects = ref([])
const subjectId = ref(null)
const categoryTree = ref([])
const tagsStr = ref('')
const saving = ref(false)
const fillBlanks = ref([])
const fillAnswers = ref([])
const prevType = ref('single')

const types = [
  { value: 'single', label: '单选' },
  { value: 'multiple', label: '多选' },
  { value: 'judge', label: '判断' },
  { value: 'fill', label: '填空' },
  { value: 'short', label: '问答' },
]

const defaultOptions = () => [
  { label: 'A', content: plainToTiptapJson(''), sort_order: 0, is_correct: false },
  { label: 'B', content: plainToTiptapJson(''), sort_order: 1, is_correct: false },
  { label: 'C', content: plainToTiptapJson(''), sort_order: 2, is_correct: false },
  { label: 'D', content: plainToTiptapJson(''), sort_order: 3, is_correct: false },
]

const form = reactive({
  category_id: null,
  type: 'single',
  stem: plainToTiptapJson(''),
  answer: '',
  analysis: plainToTiptapJson(''),
  difficulty: 2,
  content_format: 'tiptap',
  options: defaultOptions(),
})

function buildTree(cats, prefix = '') {
  return cats.map((c) => {
    const label = prefix ? `${prefix} / ${c.name}` : c.name
    const node = { id: c.id, label }
    if (c.children?.length) node.children = buildTree(c.children, label)
    return node
  })
}

async function loadCategories() {
  if (!subjectId.value) {
    categoryTree.value = []
    return
  }
  const { data } = await getCategories(subjectId.value)
  categoryTree.value = buildTree(data)
}

function onSubjectChange() {
  form.category_id = null
  loadCategories()
}

function onTypeChange() {
  const newType = form.type
  const oldType = prevType.value

  if (oldType === 'fill' && newType !== 'fill') {
    const blankCount = collectFillBlankNodes(form.stem).length
    if (blankCount > 0) {
      form.stem = stripFillBlanks(form.stem)
      ElMessage.info('已切换题型，题干中的填空标签已移除，其余内容保留')
    }
    fillBlanks.value = []
    fillAnswers.value = []
  }

  if (newType === 'fill' && oldType !== 'fill') {
    fillBlanks.value = collectFillBlankNodes(form.stem)
    fillAnswers.value = fillBlanks.value.map((b) => ({
      id: b.id,
      index: b.index,
      answer: '',
    }))
  }

  if (['single', 'multiple'].includes(newType) && !form.options.length) {
    form.options = defaultOptions()
  }
  if (newType === 'judge') form.answer = '对'

  prevType.value = newType
}

function onFillBlanksChange(blanks) {
  fillBlanks.value = blanks
  const prev = Object.fromEntries(fillAnswers.value.map((a) => [a.id, a.answer]))
  fillAnswers.value = blanks.map((b) => ({
    id: b.id,
    index: b.index,
    answer: prev[b.id] ?? '',
  }))
}

function onCorrectChange(opt, checked) {
  if (form.type === 'single') {
    form.options.forEach((o) => {
      o.is_correct = o === opt ? !!checked : false
    })
  } else {
    opt.is_correct = !!checked
  }
}

function addOption() {
  const label = String.fromCharCode(65 + form.options.length)
  form.options.push({
    label,
    content: plainToTiptapJson(''),
    sort_order: form.options.length,
    is_correct: false,
  })
}

function mapOptionsFromAnswer(options, answer, type) {
  if (!['single', 'multiple'].includes(type) || !answer) return options
  const labels =
    type === 'multiple'
      ? answer.split(/[,，]/).map((s) => s.trim().toUpperCase())
      : [answer.trim().toUpperCase()]
  return options.map((o) => ({
    ...o,
    content: plainToTiptapJson(o.content),
    is_correct: labels.includes(String(o.label).toUpperCase()),
  }))
}

function buildPayload() {
  if (!form.category_id) throw new Error('请选择章节')
  if (!categoryTree.value.length) throw new Error('请先在「科目章节」中创建章节')

  const payload = {
    category_id: form.category_id,
    type: form.type,
    stem: form.stem,
    analysis: form.analysis || plainToTiptapJson(''),
    difficulty: form.difficulty,
    content_format: 'tiptap',
    tags: tagsStr.value.split(',').map((s) => s.trim()).filter(Boolean),
    options: [],
    answer: '',
  }

  if (['single', 'multiple'].includes(form.type)) {
    payload.options = form.options.map((o, i) => ({
      label: o.label,
      content: o.content,
      sort_order: i,
      is_correct: !!o.is_correct,
    }))
    const correct = payload.options.filter((o) => o.is_correct).map((o) => o.label)
    if (form.type === 'single' && correct.length !== 1) throw new Error('单选题请勾选唯一正确答案')
    if (form.type === 'multiple' && correct.length < 1) throw new Error('多选题请至少勾选一个正确答案')
    payload.answer = form.type === 'multiple' ? correct.join(',') : correct[0]
  } else if (form.type === 'judge') {
    payload.answer = form.answer || '对'
  } else if (form.type === 'fill') {
    if (!fillBlanks.value.length) throw new Error('请至少插入一个填空')
    if (fillAnswers.value.some((a) => !String(a.answer || '').trim())) {
      throw new Error('请填写每个填空的标准答案')
    }
    payload.answer = buildFillAnswerJson(fillAnswers.value)
  } else if (form.type === 'short') {
    payload.answer = form.answer || plainToTiptapJson('')
  }

  return payload
}

function isLegacyFillAnswer(answer) {
  if (!answer) return false
  try {
    const j = JSON.parse(answer)
    if (j?.type === 'fill') {
      return (j.blanks || []).some((b) => String(b.id || '').startsWith('blank-legacy'))
    }
  } catch {
    return true
  }
  return String(answer).includes('||')
}

function loadLegacyFillQuestion(q) {
  const parsed = parseFillAnswer(q.answer)
  fillBlanks.value = collectFillBlankNodes(form.stem)
  fillAnswers.value = parsed.blanks.map((b, i) => ({
    id: b.id || `blank-legacy-${i}`,
    index: b.index || i + 1,
    answer: b.answer || '',
  }))

  if (!fillBlanks.value.length && parsed.blanks.length) {
    ElMessage.warning(
      `检测到旧版填空答案（${parsed.blanks.length} 个），已在答案区预填。请在题干中点击「插入填空」与答案一一对应后再保存。`
    )
  } else if (isLegacyFillAnswer(q.answer)) {
    ElMessage.info('旧版填空数据已迁移预填，保存后将升级为结构化 JSON 格式')
    onFillBlanksChange(fillBlanks.value)
  } else {
    onFillBlanksChange(fillBlanks.value)
  }
}

async function save() {
  try {
    const payload = buildPayload()
    saving.value = true
    if (isEdit) {
      await updateQuestion(route.params.id, payload)
      ElMessage.success('已更新')
    } else {
      await createQuestion(payload)
      ElMessage.success('已创建')
    }
    router.push('/questions')
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || e.message || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  const { data } = await getSubjects()
  subjects.value = data

  if (isEdit) {
    const { data: q } = await getQuestion(route.params.id)
    form.category_id = q.category_id
    form.type = q.type
    form.stem = plainToTiptapJson(q.stem)
    form.analysis = plainToTiptapJson(q.analysis || '')
    form.difficulty = q.difficulty
    form.content_format = q.content_format || 'tiptap'
    tagsStr.value = (q.tags || []).join(',')

    if (['single', 'multiple'].includes(q.type)) {
      form.options = mapOptionsFromAnswer(
        q.options.length ? q.options : defaultOptions(),
        q.answer,
        q.type
      )
    } else if (q.type === 'judge') {
      form.answer = q.answer
    } else if (q.type === 'fill') {
      loadLegacyFillQuestion(q)
    } else if (q.type === 'short') {
      form.answer = plainToTiptapJson(q.answer)
    }

    subjectId.value = q.category?.subject_id
    prevType.value = q.type
    await loadCategories()
  } else if (data.length) {
    subjectId.value = data[0].id
    prevType.value = form.type
    await loadCategories()
  }
})
</script>

<style scoped>
.qform-page {
  width: 100%;
}

.qform {
  width: 100%;
  max-width: none;
}

.qform :deep(.el-form-item__content) {
  flex: 1;
  min-width: 0;
}

.qform-stem :deep(.el-form-item__content),
.qform-options :deep(.el-form-item__content) {
  display: block;
  width: 100%;
}

.qform-rte {
  width: 100%;
}

.opt-list {
  width: 100%;
}

.opt-row {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  margin-bottom: 12px;
  width: 100%;
}

.opt-label-input {
  width: 52px;
  flex-shrink: 0;
}

.opt-label-input :deep(.el-input__inner) {
  text-align: center;
  font-weight: 600;
  padding: 0 4px;
}

.opt-editor-wrap {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: row;
  align-items: stretch;
  gap: 6px;
}

.opt-editor {
  flex: 1;
  min-width: 0;
}

.opt-remove-wrap {
  flex-shrink: 0;
  display: flex;
  align-items: flex-end;
  padding-bottom: 8px;
}

.opt-actions {
  flex-shrink: 0;
  display: flex;
  align-items: flex-start;
  padding-top: 36px;
}

.opt-remove {
  --el-button-size: 28px;
}

.hint-warn {
  margin-top: 6px;
  font-size: 13px;
  color: #e6a23c;
}

.hint-warn a {
  color: var(--app-accent, #0d9488);
}
</style>
