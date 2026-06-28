import { Node, mergeAttributes } from '@tiptap/core'
import { v4 as uuidv4 } from 'uuid'

export const FillBlank = Node.create({
  name: 'fillBlank',
  inline: true,
  group: 'inline',
  atom: true,
  selectable: true,

  addAttributes() {
    return {
      id: { default: null },
      index: { default: 1 },
      label: { default: '填空1' },
    }
  },

  parseHTML() {
    return [{ tag: 'span[data-fill-blank]' }]
  },

  renderHTML({ node, HTMLAttributes }) {
    return [
      'span',
      mergeAttributes(HTMLAttributes, {
        'data-fill-blank': node.attrs.id || '',
        class: 'fill-blank-tag',
      }),
      node.attrs.label || '填空',
    ]
  },

  addCommands() {
    return {
      insertFillBlank:
        () =>
        ({ chain, editor }) => {
          const existing = []
          editor.state.doc.descendants((node) => {
            if (node.type.name === 'fillBlank') existing.push(node.attrs.index || 0)
          })
          const index = (existing.length ? Math.max(...existing) : 0) + 1
          const id = `blank-${uuidv4().slice(0, 8)}`
          return chain()
            .insertContent({
              type: 'fillBlank',
              attrs: { id, index, label: `填空${index}` },
            })
            .run()
        },
    }
  },
})
