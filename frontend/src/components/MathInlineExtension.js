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
    return ({ node }) => {
      const dom = document.createElement('span')
      dom.className = 'math-inline'
      dom.dataset.latex = node.attrs.latex
      dom.innerHTML = renderLatex(node.attrs.latex)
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
