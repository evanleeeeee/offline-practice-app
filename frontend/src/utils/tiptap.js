export function defaultDoc() {
  return { type: 'doc', content: [{ type: 'paragraph', content: [] }] }
}

export function parseDoc(stored) {
  if (!stored) return defaultDoc()
  if (typeof stored === 'object') return stored
  try {
    const parsed = JSON.parse(stored)
    if (parsed?.type === 'doc') return parsed
  } catch {
    /* plain text */
  }
  return {
    type: 'doc',
    content: [{ type: 'paragraph', content: stored ? [{ type: 'text', text: String(stored) }] : [] }],
  }
}

export function docToJson(doc) {
  return JSON.stringify(doc ?? defaultDoc())
}

export function plainToTiptapJson(text) {
  if (!text) return docToJson(defaultDoc())
  try {
    const parsed = JSON.parse(text)
    if (parsed?.type === 'doc') return text
  } catch {
    /* fall through */
  }
  return docToJson(parseDoc(text))
}

export function isTiptapJson(text) {
  if (!text) return false
  try {
    return JSON.parse(text)?.type === 'doc'
  } catch {
    return false
  }
}

export function extractPlainText(docOrJson) {
  const doc = typeof docOrJson === 'string' ? parseDoc(docOrJson) : docOrJson
  const parts = []
  walk(doc, (node) => {
    if (node.type === 'text' && node.text) parts.push(node.text)
    if (node.type === 'fillBlank') parts.push('____')
    if (node.type === 'mathInline' && node.attrs?.latex) parts.push(node.attrs.latex)
    if (node.type === 'image') parts.push('[图片]')
    if (node.type === 'codeBlock') {
      const inner = (node.content || [])
        .map((c) => {
          if (c.type === 'text') return c.text || ''
          if (c.type === 'fillBlank') return '____'
          return ''
        })
        .join('')
      parts.push(inner || '[代码]')
    }
  })
  return parts.join('').trim()
}

function escapeHtml(text) {
  return String(text ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

function applyTextMarks(text, marks) {
  let html = escapeHtml(text)
  if (!marks?.length) return html
  for (const mark of marks) {
    if (mark.type === 'bold') html = `<strong>${html}</strong>`
    if (mark.type === 'italic') html = `<em>${html}</em>`
    if (mark.type === 'code') html = `<code class="sp-inline-code">${html}</code>`
  }
  return html
}

function renderStemPreview(stored, renderMath) {
  if (!stored) return ''
  if (!isTiptapJson(stored)) return escapeHtml(stored)
  const doc = parseDoc(stored)

  function inline(nodes) {
    return (nodes || [])
      .map((node) => {
        if (node.type === 'text') return applyTextMarks(node.text || '', node.marks)
        if (node.type === 'hardBreak') return ' '
        if (node.type === 'mathInline') {
          const latex = node.attrs?.latex || ''
          return renderMath ? renderMath(latex) : `<span class="sp-math">${escapeHtml(latex)}</span>`
        }
        if (node.type === 'fillBlank') return '<span class="sp-blank">____</span>'
        if (node.type === 'image') {
          const src = node.attrs?.src || ''
          if (!src) return '<span class="sp-tag">[图片]</span>'
          return `<img class="sp-img" src="${escapeHtml(src)}" alt="" loading="lazy" />`
        }
        if (node.content) return inline(node.content)
        return ''
      })
      .join('')
  }

  function block(nodes) {
    return (nodes || [])
      .map((node) => {
        if (node.type === 'paragraph') {
          const t = inline(node.content)
          return t ? `<span class="sp-line">${t}</span>` : ''
        }
    if (node.type === 'codeBlock') {
      const code = (node.content || [])
        .map((c) => {
          if (c.type === 'text') return c.text || ''
          if (c.type === 'fillBlank') return '____'
          return ''
        })
        .join('')
      const snippet = code.length > 48 ? `${code.slice(0, 48)}…` : code
      return `<code class="sp-code">${escapeHtml(snippet) || '[代码]'}</code>`
    }
        if (node.type === 'bulletList' || node.type === 'orderedList') {
          return block(node.content)
        }
        if (node.type === 'listItem') {
          const t = inline(node.content) || block(node.content)
          return t ? `<span class="sp-line">${t}</span>` : ''
        }
        const t = inline(node.content)
        return t ? `<span class="sp-line">${t}</span>` : ''
      })
      .filter(Boolean)
      .join(' ')
  }

  return block(doc.content) || '<span class="sp-empty">（空题干）</span>'
}

/** 列表/摘要用：将 TipTap JSON 转为 HTML；renderMath 用于 KaTeX 渲染公式 */
export function stemPreviewHtml(stored, renderMath) {
  return renderStemPreview(stored, renderMath)
}

/** 纯文本摘要（搜索 tooltip、无障碍） */
export function stemPreviewText(stored) {
  if (!stored) return ''
  if (isTiptapJson(stored)) return extractPlainText(stored) || '（富文本题干）'
  return stored
}

function walk(node, fn) {
  if (!node) return
  fn(node)
  if (Array.isArray(node.content)) node.content.forEach((c) => walk(c, fn))
}

export function collectFillBlankNodes(docOrJson) {
  const doc = typeof docOrJson === 'string' ? parseDoc(docOrJson) : docOrJson
  const nodes = []
  walk(doc, (node) => {
    if (node.type === 'fillBlank') {
      nodes.push({
        id: node.attrs?.id,
        index: node.attrs?.index ?? nodes.length + 1,
        label: node.attrs?.label ?? `填空${nodes.length + 1}`,
      })
    }
  })
  return nodes.sort((a, b) => a.index - b.index)
}

export function reindexFillBlanks(doc) {
  const blanks = collectFillBlankNodes(doc)
  const idToIndex = Object.fromEntries(blanks.map((b, i) => [b.id, i + 1]))
  function patch(node) {
    if (node.type === 'fillBlank' && node.attrs?.id) {
      const idx = idToIndex[node.attrs.id] ?? node.attrs.index
      return {
        ...node,
        attrs: { ...node.attrs, index: idx, label: `填空${idx}` },
      }
    }
    if (node.content) {
      return { ...node, content: node.content.map(patch) }
    }
    return node
  }
  return patch(doc)
}

export function parseFillAnswer(answer) {
  if (!answer) return { type: 'fill', blanks: [] }
  try {
    const j = JSON.parse(answer)
    if (j?.type === 'fill' && Array.isArray(j.blanks)) return j
  } catch {
    /* legacy */
  }
  if (String(answer).includes('||')) {
    return {
      type: 'fill',
      blanks: String(answer)
        .split('||')
        .map((a, i) => ({ id: `blank-legacy-${i}`, index: i + 1, answer: a.trim() })),
    }
  }
  if (answer.trim()) {
    return { type: 'fill', blanks: [{ id: 'blank-legacy-0', index: 1, answer: answer.trim() }] }
  }
  return { type: 'fill', blanks: [] }
}

export function stripFillBlanks(docOrJson) {
  const doc = typeof docOrJson === 'string' ? parseDoc(docOrJson) : docOrJson
  function patch(node) {
    if (!node || typeof node !== 'object') return null
    if (node.type === 'fillBlank') return null
    if (Array.isArray(node.content)) {
      const content = node.content.map(patch).filter(Boolean)
      return { ...node, content }
    }
    return node
  }
  const next = patch(doc)
  return docToJson(next?.type === 'doc' ? next : defaultDoc())
}

export function buildFillAnswerJson(blanks) {
  return JSON.stringify({
    type: 'fill',
    blanks: blanks.map((b, i) => ({
      id: b.id,
      index: i + 1,
      answer: (b.answer ?? '').trim(),
    })),
  })
}
