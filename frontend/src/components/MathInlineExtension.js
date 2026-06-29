import { Node, mergeAttributes } from '@tiptap/core'
import katex from 'katex'

function renderLatex(latex) {
  try {
    return katex.renderToString(latex || '', { throwOnError: false, displayMode: false })
  } catch {
    return latex || ''
  }
}

export const MathInline = Node.create({
  name: 'mathInline',
  inline: true,
  group: 'inline',
  atom: true,
  selectable: true,

  addOptions() {
    return {
      onEdit: null,
    }
  },

  addAttributes() {
    return {
      latex: { default: '' },
    }
  },

  parseHTML() {
    return [{ tag: 'span[data-math-inline]' }]
  },

  renderHTML({ node }) {
    return [
      'span',
      mergeAttributes({
        'data-math-inline': '',
        class: 'math-inline',
        'data-latex': node.attrs.latex,
      }),
      node.attrs.latex,
    ]
  },

  addNodeView() {
    return ({ node, editor, getPos }) => {
      const onEdit = this.options.onEdit
      const dom = document.createElement('span')
      dom.className = 'math-inline'
      dom.dataset.latex = node.attrs.latex
      dom.title = editor.isEditable && onEdit ? '点击编辑公式' : ''
      dom.innerHTML = renderLatex(node.attrs.latex)

      dom.addEventListener('click', async (e) => {
        if (!editor.isEditable || !onEdit) return
        e.preventDefault()
        e.stopPropagation()
        const pos = getPos()
        if (typeof pos !== 'number') return
        const current = editor.state.doc.nodeAt(pos)
        if (!current || current.type.name !== 'mathInline') return
        const newLatex = await onEdit(current.attrs.latex || '')
        if (!newLatex) return
        editor
          .chain()
          .focus()
          .setNodeSelection(pos)
          .updateAttributes('mathInline', { latex: newLatex })
          .run()
      })

      return {
        dom,
        update(updatedNode) {
          if (updatedNode.type.name !== 'mathInline') return false
          dom.dataset.latex = updatedNode.attrs.latex
          dom.innerHTML = renderLatex(updatedNode.attrs.latex)
          return true
        },
      }
    }
  },

  addCommands() {
    return {
      insertMath:
        (latex) =>
        ({ chain }) =>
          chain()
            .insertContent({ type: 'mathInline', attrs: { latex: latex || 'x' } })
            .run(),
    }
  },
})
