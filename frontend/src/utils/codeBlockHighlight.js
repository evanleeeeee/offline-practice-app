/** 代码高亮时用于占位填空位的固定长度字符串（不参与真实判分） */
export const BLANK_PLACEHOLDER = '\uE000\uE000\uE000\uE000'

export function codeBlockSegmentsFromJson(block) {
  const segments = []
  for (const child of block.content || []) {
    if (child.type === 'text' && child.text) {
      segments.push({ kind: 'text', text: child.text })
    } else if (child.type === 'fillBlank') {
      segments.push({
        kind: 'blank',
        id: child.attrs?.id,
        index: child.attrs?.index,
        label: child.attrs?.label,
      })
    }
  }
  return segments
}

export function codeBlockSegmentsFromPmNode(node) {
  const segments = []
  node.forEach((child) => {
    if (child.isText) {
      segments.push({ kind: 'text', text: child.text })
    } else if (child.type.name === 'fillBlank') {
      segments.push({
        kind: 'blank',
        id: child.attrs.id,
        index: child.attrs.index,
        label: child.attrs.label,
      })
    }
  })
  return segments
}

export function segmentsToPlaceholderText(segments, placeholder = BLANK_PLACEHOLDER) {
  return segments.map((s) => (s.kind === 'text' ? s.text : placeholder)).join('')
}

function parseHighlightNodes(nodes, className = []) {
  return nodes
    .map((node) => {
      const classes = [...className, ...(node.properties?.className || [])]
      if (node.children) return parseHighlightNodes(node.children, classes)
      return { text: node.value || '', classes }
    })
    .flat()
}

function getHighlightNodes(result) {
  return result.value || result.children || []
}

function highlightSynthetic(text, language, lowlight, defaultLanguage) {
  const lang = language || defaultLanguage
  const languages = lowlight.listLanguages()
  const canUse =
    lang && (languages.includes(lang) || lowlight.registered?.(lang))
  return canUse ? lowlight.highlight(lang, text) : lowlight.highlightAuto(text)
}

function buildCharClassMap(flatParts, totalLength) {
  const map = new Array(totalLength).fill('')
  let pos = 0
  for (const part of flatParts) {
    const cls = part.classes?.join(' ') || ''
    for (let i = 0; i < part.text.length; i++) {
      if (pos + i < totalLength) map[pos + i] = cls
    }
    pos += part.text.length
  }
  return map
}

function buildCharSegmentMap(segments, placeholder = BLANK_PLACEHOLDER) {
  const map = []
  for (let si = 0; si < segments.length; si++) {
    const seg = segments[si]
    const len = seg.kind === 'text' ? seg.text.length : placeholder.length
    for (let i = 0; i < len; i++) map.push(si)
  }
  return map
}

/** 将代码段转为「高亮文本片 + 填空位」交替列表，供展示/作答渲染 */
export function renderCodeBlockParts(segments, language, lowlight, defaultLanguage) {
  if (!segments.length) return []

  const synthetic = segmentsToPlaceholderText(segments)
  const flat = parseHighlightNodes(getHighlightNodes(highlightSynthetic(synthetic, language, lowlight, defaultLanguage)))
  const charClasses = buildCharClassMap(flat, synthetic.length)
  const charSegments = buildCharSegmentMap(segments)

  const parts = []
  let ci = 0
  while (ci < synthetic.length) {
    const segIdx = charSegments[ci]
    const seg = segments[segIdx]

    if (seg.kind === 'blank') {
      const last = parts[parts.length - 1]
      if (!last || last.kind !== 'blank' || last.id !== seg.id) {
        parts.push({ kind: 'blank', id: seg.id, index: seg.index, label: seg.label })
      }
      ci += BLANK_PLACEHOLDER.length
      continue
    }

    const start = ci
    const cls = charClasses[ci]
    while (ci < synthetic.length && charSegments[ci] === segIdx && charClasses[ci] === cls) ci++
    parts.push({ kind: 'highlight', text: synthetic.slice(start, ci), classes: cls })
  }

  return parts
}

/** 将 parts 按换行拆成多行，保证填空与同行代码在一起渲染 */
export function groupCodeBlockPartsByLine(parts) {
  const lines = [[]]

  function pushPart(part) {
    lines[lines.length - 1].push(part)
  }

  function startNewLine() {
    lines.push([])
  }

  for (const part of parts) {
    if (part.kind === 'blank') {
      pushPart(part)
      continue
    }

    const chunks = part.text.split('\n')
    for (let i = 0; i < chunks.length; i++) {
      if (i > 0) startNewLine()
      if (chunks[i]) {
        pushPart({ kind: 'highlight', text: chunks[i], classes: part.classes })
      }
    }
  }

  return lines.length ? lines : [[]]
}

export function lineCountFromSegments(segments) {
  const text = segmentsToPlaceholderText(segments)
  return Math.max(1, text.split('\n').length)
}

/** 为 ProseMirror 代码块生成带填空占位的字符 → 文档位置映射，供装饰高亮使用 */
export function buildCodeBlockHighlightMap(blockNode, blockPos, placeholder = BLANK_PLACEHOLDER) {
  const highlightChars = []
  const docPositions = []

  let docPos = blockPos + 1
  blockNode.forEach((child) => {
    if (child.isText) {
      for (let i = 0; i < child.text.length; i++) {
        highlightChars.push(child.text[i])
        docPositions.push(docPos + i)
      }
      docPos += child.text.length
    } else if (child.type.name === 'fillBlank') {
      for (let i = 0; i < placeholder.length; i++) {
        highlightChars.push(placeholder[i])
        docPositions.push(docPos)
      }
      docPos += child.nodeSize
    }
  })

  return {
    text: highlightChars.join(''),
    docPositions,
  }
}

export function decorationsFromHighlightMap({ text, docPositions }, language, lowlight, defaultLanguage) {
  const flat = parseHighlightNodes(
    getHighlightNodes(highlightSynthetic(text, language, lowlight, defaultLanguage))
  )

  const decorations = []
  let hi = 0
  for (const part of flat) {
    const startHi = hi
    const endHi = hi + part.text.length
    hi = endHi

    if (!part.classes?.length || startHi >= docPositions.length) continue

    const docFrom = docPositions[startHi]
    const docTo = (docPositions[Math.min(endHi - 1, docPositions.length - 1)] ?? docFrom) + 1

    if (docFrom != null && docTo > docFrom) {
      decorations.push({ from: docFrom, to: docTo, class: part.classes.join(' ') })
    }
  }

  return decorations
}
