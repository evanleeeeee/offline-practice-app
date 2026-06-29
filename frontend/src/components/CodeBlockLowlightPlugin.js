import { findChildren } from '@tiptap/core'
import { Plugin, PluginKey } from '@tiptap/pm/state'
import { Decoration, DecorationSet } from '@tiptap/pm/view'
import {
  buildCodeBlockHighlightMap,
  decorationsFromHighlightMap,
} from '@/utils/codeBlockHighlight.js'

function getDecorations({ doc, name, lowlight, defaultLanguage }) {
  const decorations = []

  findChildren(doc, (node) => node.type.name === name).forEach((block) => {
    const language = block.node.attrs.language || defaultLanguage
    const map = buildCodeBlockHighlightMap(block.node, block.pos)
    if (!map.text) return

    decorationsFromHighlightMap(map, language, lowlight, defaultLanguage).forEach((d) => {
      decorations.push(
        Decoration.inline(d.from, d.to, {
          class: d.class,
        })
      )
    })
  })

  return DecorationSet.create(doc, decorations)
}

export function CodeBlockLowlightPlugin({ name, lowlight, defaultLanguage }) {
  const plugin = new Plugin({
    key: new PluginKey('codeBlockLowlight'),

    state: {
      init: (_, { doc }) => getDecorations({ doc, name, lowlight, defaultLanguage }),
      apply: (transaction, decorationSet, oldState, newState) => {
        const oldNodeName = oldState.selection.$head.parent.type.name
        const newNodeName = newState.selection.$head.parent.type.name
        const oldNodes = findChildren(oldState.doc, (node) => node.type.name === name)
        const newNodes = findChildren(newState.doc, (node) => node.type.name === name)

        if (
          transaction.docChanged &&
          ([oldNodeName, newNodeName].includes(name) ||
            newNodes.length !== oldNodes.length ||
            transaction.steps.some((step) => {
              return (
                step.from !== undefined &&
                step.to !== undefined &&
                oldNodes.some((node) => node.pos >= step.from && node.pos + node.node.nodeSize <= step.to)
              )
            }))
        ) {
          return getDecorations({ doc: transaction.doc, name, lowlight, defaultLanguage })
        }

        return decorationSet.map(transaction.mapping, transaction.doc)
      },
    },

    props: {
      decorations(state) {
        return plugin.getState(state)
      },
    },
  })

  return plugin
}
