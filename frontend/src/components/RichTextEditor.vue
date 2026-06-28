<template>
  <div class="rte" :class="{ disabled }">
    <div v-if="!disabled" class="rte-toolbar">
      <el-button-group size="small">
        <el-button @click="cmd('toggleBold')"><strong>B</strong></el-button>
        <el-button @click="cmd('toggleItalic')"><em>I</em></el-button>
        <el-button @click="cmd('toggleBulletList')">列表</el-button>
        <el-button @click="insertCodeBlock">代码</el-button>
        <el-button @click="pickImage">图片</el-button>
        <el-button @click="insertFormula">公式</el-button>
        <el-button v-if="enableFillBlank" type="primary" plain @click="cmd('insertFillBlank')">插入填空</el-button>
      </el-button-group>
    </div>
    <editor-content v-if="editor" :editor="editor" class="rte-body" />
    <input ref="fileInput" type="file" accept="image/*" hidden @change="onImagePicked" />
  </div>
</template>

<script setup>
import { onBeforeUnmount, ref, watch } from 'vue'
import { useEditor, EditorContent } from '@tiptap/vue-3'
import { ElMessage, ElMessageBox } from 'element-plus'
import { uploadAttachment } from '@/api'
import { docToJson, parseDoc, reindexFillBlanks, collectFillBlankNodes } from '@/utils/tiptap'
import { buildTiptapExtensions } from '@/utils/tiptapExtensions'

const props = defineProps({
  modelValue: { type: String, default: '' },
  placeholder: { type: String, default: '请输入内容…' },
  enableFillBlank: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue', 'fill-blanks-change'])

const fileInput = ref(null)

const editor = useEditor({
  content: parseDoc(props.modelValue),
  extensions: buildTiptapExtensions({
    placeholder: props.placeholder,
    enableFillBlank: true,
  }),
  editable: !props.disabled,
  onUpdate: ({ editor: ed }) => {
    let json = ed.getJSON()
    if (props.enableFillBlank) json = reindexFillBlanks(json)
    emit('update:modelValue', docToJson(json))
    if (props.enableFillBlank) emit('fill-blanks-change', collectFillBlankNodes(json))
  },
})

function cmd(name) {
  editor.value?.chain().focus()[name]().run()
}

function insertCodeBlock() {
  const ed = editor.value
  if (!ed) return
  if (ed.isActive('codeBlock')) {
    ed.chain().focus().exitCode().run()
    return
  }
  ed.chain().focus().insertCodeBlock().run()
}

async function insertFormula() {
  try {
    const { value } = await ElMessageBox.prompt('输入 LaTeX 公式', '插入公式', {
      inputPlaceholder: '例如 E=mc^2 或 \\frac{a}{b}',
      confirmButtonText: '插入',
    })
    if (value?.trim()) editor.value?.chain().focus().insertMath(value.trim()).run()
  } catch {
    /* cancelled */
  }
}

function pickImage() {
  fileInput.value?.click()
}

async function onImagePicked(e) {
  const file = e.target.files?.[0]
  e.target.value = ''
  if (!file) return
  try {
    const { data } = await uploadAttachment(file)
    editor.value?.chain().focus().setImage({ src: data.url }).run()
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '图片上传失败')
  }
}

watch(
  () => props.modelValue,
  (val) => {
    if (!editor.value) return
    const current = docToJson(editor.value.getJSON())
    const incoming = docToJson(parseDoc(val))
    if (current !== incoming) {
      editor.value.commands.setContent(parseDoc(val), false)
      if (props.enableFillBlank) emit('fill-blanks-change', collectFillBlankNodes(parseDoc(val)))
    }
  }
)

watch(
  () => props.enableFillBlank,
  () => {
    if (editor.value && props.enableFillBlank) {
      emit('fill-blanks-change', collectFillBlankNodes(editor.value.getJSON()))
    }
  },
  { immediate: true }
)

onBeforeUnmount(() => editor.value?.destroy())
</script>

<style scoped>
.rte {
  border: 1px solid var(--app-border, #e5e7eb);
  border-radius: var(--app-radius-sm, 8px);
  background: #fff;
  width: 100%;
  box-sizing: border-box;
}
.rte-toolbar {
  padding: 8px 10px;
  border-bottom: 1px solid var(--app-border, #e5e7eb);
  background: #fafafa;
}
.rte-body :deep(.ProseMirror) {
  min-height: 120px;
  padding: 12px 14px;
  outline: none;
  line-height: 1.65;
}
.rte-body :deep(.ProseMirror p.is-editor-empty:first-child::before) {
  color: #aaa;
  content: attr(data-placeholder);
  float: left;
  height: 0;
  pointer-events: none;
}
.rte-body :deep(.fill-blank-tag) {
  display: inline-block;
  padding: 2px 10px;
  margin: 0 2px;
  border-radius: 6px;
  background: rgba(13, 148, 136, 0.12);
  color: #0d9488;
  font-size: 13px;
  font-weight: 600;
  border: 1px dashed #0d9488;
  user-select: none;
}
.rte-body :deep(.math-inline) {
  display: inline-block;
  padding: 0 4px;
  margin: 0 2px;
  vertical-align: middle;
}
.rte-body :deep(.ProseMirror img) {
  max-width: 100%;
  height: auto;
  border-radius: 6px;
}
.rte.disabled .rte-toolbar {
  display: none;
}
</style>
