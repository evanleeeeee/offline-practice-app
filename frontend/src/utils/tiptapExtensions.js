import StarterKit from '@tiptap/starter-kit'
import Image from '@tiptap/extension-image'
import Placeholder from '@tiptap/extension-placeholder'
import { CodeBlockEnhanced } from '@/components/CodeBlockExtension.js'
import { FillBlank } from '@/components/FillBlankExtension.js'
import { MathInline } from '@/components/MathInlineExtension.js'

export function buildTiptapExtensions(options = {}) {
  const { placeholder = '', enableFillBlank = true, onMathEdit = null } = options
  const extensions = [
    StarterKit.configure({ codeBlock: false }),
    CodeBlockEnhanced,
    Image.configure({ inline: true, allowBase64: false }),
    MathInline.configure({ onEdit: onMathEdit }),
  ]
  if (placeholder) {
    extensions.push(Placeholder.configure({ placeholder }))
  }
  if (enableFillBlank) {
    extensions.push(FillBlank)
  }
  return extensions
}
