import CodeBlockLowlight from '@tiptap/extension-code-block-lowlight'
import { createLowlight, common } from 'lowlight'
import { CODE_BLOCK_LANGUAGES, DEFAULT_CODE_LANGUAGE } from '@/utils/codeBlockLanguages.js'
import { CodeBlockLowlightPlugin } from '@/components/CodeBlockLowlightPlugin.js'
import { codeBlockSegmentsFromPmNode, lineCountFromSegments } from '@/utils/codeBlockHighlight.js'

export const lowlight = createLowlight(common)

const LANGUAGE_CLASS_PREFIX = 'language-'

function updateGutter(gutter, node) {
  const segments = codeBlockSegmentsFromPmNode(node)
  const lineCount = lineCountFromSegments(segments)
  gutter.textContent = Array.from({ length: lineCount }, (_, i) => String(i + 1)).join('\n')
}

function applyLanguageClass(codeEl, language) {
  codeEl.className = language ? `${LANGUAGE_CLASS_PREFIX}${language}` : ''
}

function disableSpellcheck(el) {
  el.spellcheck = false
  el.setAttribute('spellcheck', 'false')
  el.setAttribute('autocorrect', 'off')
  el.setAttribute('autocapitalize', 'off')
  el.setAttribute('autocomplete', 'off')
  el.setAttribute('data-gramm', 'false')
  el.setAttribute('data-gramm_editor', 'false')
  el.setAttribute('data-enable-grammarly', 'false')
}

function buildLanguageSelect(current) {
  const select = document.createElement('select')
  select.className = 'code-block-lang'
  select.title = '代码语言'
  for (const lang of CODE_BLOCK_LANGUAGES) {
    const opt = document.createElement('option')
    opt.value = lang.value
    opt.textContent = lang.label
    if (lang.value === current) opt.selected = true
    select.appendChild(opt)
  }
  return select
}

function syncHeader(header, node, editable) {
  const titleEl = header.querySelector('.code-block-title')
  const langEl = header.querySelector('.code-block-lang')
  const langReadonly = header.querySelector('.code-block-lang-readonly')

  if (titleEl) {
    if (titleEl.value !== (node.attrs.title || '')) {
      titleEl.value = node.attrs.title || ''
    }
    titleEl.disabled = !editable
    titleEl.style.display = !editable && !node.attrs.title ? 'none' : ''
  }
  if (langEl) {
    const lang = node.attrs.language || DEFAULT_CODE_LANGUAGE
    if (langEl.value !== lang) langEl.value = lang
    langEl.disabled = !editable
    langEl.style.display = editable ? '' : 'none'
  }
  if (langReadonly) {
    const label =
      CODE_BLOCK_LANGUAGES.find((l) => l.value === (node.attrs.language || DEFAULT_CODE_LANGUAGE))
        ?.label || node.attrs.language
    langReadonly.textContent = label
    langReadonly.style.display = editable ? 'none' : ''
  }
}

export const CodeBlockEnhanced = CodeBlockLowlight.extend({
  content: '(text | fillBlank)*',

  addOptions() {
    return {
      ...this.parent?.(),
      lowlight,
      defaultLanguage: DEFAULT_CODE_LANGUAGE,
      exitOnArrowDown: true,
      exitOnTripleEnter: true,
      languageClassPrefix: LANGUAGE_CLASS_PREFIX,
      HTMLAttributes: { class: 'code-block-pre' },
    }
  },

  addAttributes() {
    return {
      ...this.parent?.(),
      title: {
        default: '',
        parseHTML: (el) => el.getAttribute('data-code-title') || '',
        renderHTML: (attrs) => (attrs.title ? { 'data-code-title': attrs.title } : {}),
      },
    }
  },

  addNodeView() {
    return ({ node, HTMLAttributes, getPos, editor }) => {
      const outer = document.createElement('div')
      outer.className = 'code-block-outer'

      const header = document.createElement('div')
      header.className = 'code-block-header'
      header.contentEditable = 'false'

      const titleInput = document.createElement('input')
      titleInput.type = 'text'
      titleInput.className = 'code-block-title'
      titleInput.placeholder = '代码标题（可选）'
      titleInput.value = node.attrs.title || ''
      disableSpellcheck(titleInput)

      const langSelect = buildLanguageSelect(node.attrs.language || DEFAULT_CODE_LANGUAGE)

      const langReadonly = document.createElement('span')
      langReadonly.className = 'code-block-lang-readonly'

      header.appendChild(titleInput)
      header.appendChild(langSelect)
      header.appendChild(langReadonly)

      const wrapper = document.createElement('div')
      wrapper.className = 'code-block-wrap'

      const gutter = document.createElement('div')
      gutter.className = 'code-block-ln'
      gutter.setAttribute('aria-hidden', 'true')

      const pre = document.createElement('pre')
      pre.className = 'code-block-pre'
      Object.entries(HTMLAttributes || {}).forEach(([key, val]) => {
        if (val != null) pre.setAttribute(key, val)
      })

      const code = document.createElement('code')
      applyLanguageClass(code, node.attrs.language || DEFAULT_CODE_LANGUAGE)
      disableSpellcheck(code)
      pre.appendChild(code)
      wrapper.appendChild(gutter)
      wrapper.appendChild(pre)
      outer.appendChild(header)
      outer.appendChild(wrapper)
      updateGutter(gutter, node)

      const patchAttrs = (partial) => {
        const pos = typeof getPos === 'function' ? getPos() : undefined
        if (pos == null) return
        const current = editor.state.doc.nodeAt(pos)
        if (!current) return
        editor.view.dispatch(
          editor.state.tr.setNodeMarkup(pos, undefined, { ...current.attrs, ...partial })
        )
      }

      titleInput.addEventListener('input', () => {
        patchAttrs({ title: titleInput.value })
      })

      titleInput.addEventListener('mousedown', (e) => e.stopPropagation())
      titleInput.addEventListener('click', (e) => e.stopPropagation())

      langSelect.addEventListener('change', () => {
        applyLanguageClass(code, langSelect.value)
        patchAttrs({ language: langSelect.value })
      })

      langSelect.addEventListener('mousedown', (e) => e.stopPropagation())

      header.addEventListener('mousedown', (e) => {
        if (e.target !== titleInput && e.target !== langSelect) {
          e.preventDefault()
        }
      })

      syncHeader(header, node, editor.isEditable)

      return {
        dom: outer,
        contentDOM: code,
        update(updatedNode) {
          if (updatedNode.type.name !== 'codeBlock') return false
          applyLanguageClass(code, updatedNode.attrs.language || DEFAULT_CODE_LANGUAGE)
          updateGutter(gutter, updatedNode)
          syncHeader(header, updatedNode, editor.isEditable)
          return true
        },
        ignoreMutation(mutation) {
          return header.contains(mutation.target)
        },
      }
    }
  },

  addProseMirrorPlugins() {
    return [
      ...(this.parent?.() || []).filter((plugin) => plugin.spec.key?.key !== 'lowlight'),
      CodeBlockLowlightPlugin({
        name: this.name,
        lowlight: this.options.lowlight,
        defaultLanguage: this.options.defaultLanguage,
      }),
    ]
  },

  addCommands() {
    return {
      ...this.parent?.(),
      insertCodeBlock:
        (attributes = {}) =>
        ({ chain, state }) => {
          const attrs = {
            language: DEFAULT_CODE_LANGUAGE,
            title: '',
            ...attributes,
          }
          const { $from } = state.selection
          const { schema } = state
          const paragraph = schema.nodes.paragraph.create()

          if ($from.parent.type.name === this.name) {
            return chain().exitCode().focus().run()
          }

          const isEmptyParagraph =
            $from.parent.type.name === 'paragraph' && $from.parent.content.size === 0

          if (isEmptyParagraph) {
            return chain()
              .setCodeBlock(attrs)
              .command(({ tr, dispatch }) => {
                const endPos = tr.doc.content.size
                if (!tr.doc.lastChild || tr.doc.lastChild.type.name !== 'paragraph') {
                  tr.insert(endPos, paragraph)
                }
                if (dispatch) dispatch(tr)
                return true
              })
              .run()
          }

          const insertPos = $from.after()
          return chain()
            .insertContentAt(insertPos, [
              { type: 'codeBlock', attrs, content: [] },
              { type: 'paragraph' },
            ])
            .setTextSelection(insertPos + 1)
            .run()
        },
    }
  },

  addKeyboardShortcuts() {
    return {
      ...this.parent?.(),
      'Mod-Enter': () => this.editor.commands.exitCode(),
    }
  },
})
