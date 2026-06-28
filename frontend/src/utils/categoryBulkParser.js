/**
 * 批量章节文本 → 树形结构
 * 支持：路径(/) | 缩进 | 多级编号 | 纯平铺
 */

function trimLine(line) {
  return line.replace(/\s+$/, '')
}

function emptyTree() {
  return { name: '__root__', children: [] }
}

function findOrAddChild(parent, name) {
  let node = parent.children.find((c) => c.name === name)
  if (!node) {
    node = { name, children: [], _uid: `${name}-${Math.random().toString(36).slice(2, 8)}` }
    parent.children.push(node)
  }
  return node
}

function parsePathLines(lines) {
  const root = emptyTree()
  for (const line of lines) {
    const raw = trimLine(line)
    if (!raw.trim()) continue
    const segments = raw
      .split(/[/／>＞|｜\\]+/)
      .map((s) => s.trim())
      .filter(Boolean)
    if (!segments.length) continue
    let cur = root
    for (const seg of segments) {
      cur = findOrAddChild(cur, seg)
    }
  }
  return root.children
}

function parseIndentLines(lines) {
  const root = emptyTree()
  const stack = [{ node: root, depth: -1 }]
  for (const line of lines) {
    if (!line.trim()) continue
    const m = line.match(/^(\t*)( *)/)
    const tabs = m[1].length
    const spaces = m[2].length
    const depth = tabs + Math.floor(spaces / 2)
    const name = line.trim()
    if (!name) continue
    while (stack.length > 1 && stack[stack.length - 1].depth >= depth) {
      stack.pop()
    }
    const parent = stack[stack.length - 1].node
    const node = findOrAddChild(parent, name)
    stack.push({ node, depth })
  }
  return root.children
}

function parseNumberLines(lines) {
  const root = emptyTree()
  const stack = [{ node: root, depth: -1 }]
  for (const line of lines) {
    const raw = trimLine(line)
    if (!raw) continue
    const m = raw.match(/^(\d+(?:\.\d+)*)\s*[.、．)）]?\s*(.+)$/)
    if (!m) {
      findOrAddChild(root, raw)
      continue
    }
    const depth = m[1].split('.').length - 1
    const name = m[2].trim()
    if (!name) continue
    while (stack.length > 1 && stack[stack.length - 1].depth >= depth) {
      stack.pop()
    }
    const parent = stack[stack.length - 1].node
    const node = findOrAddChild(parent, name)
    stack.push({ node, depth })
  }
  return root.children
}

function parseFlatLines(lines) {
  const root = emptyTree()
  for (const line of lines) {
    const name = trimLine(line).trim()
    if (name) findOrAddChild(root, name)
  }
  return root.children
}

export function detectBulkFormat(lines) {
  const nonEmpty = lines.filter((l) => l.trim())
  if (!nonEmpty.length) return 'flat'
  let pathCount = 0
  let indentCount = 0
  let numberCount = 0
  for (const line of nonEmpty) {
    if (/[/／>＞|｜\\]/.test(line)) pathCount++
    if (/^\t+/.test(line) || /^ {2,}\S/.test(line)) indentCount++
    if (/^\d+(?:\.\d+)*\s*[.、．)）]?\s*\S/.test(line.trim())) numberCount++
  }
  if (pathCount > 0 && pathCount >= indentCount && pathCount >= numberCount) return 'path'
  if (indentCount > 0 && indentCount >= numberCount) return 'indent'
  if (numberCount > 0) return 'number'
  return 'flat'
}

function parseByFormat(lines, format) {
  switch (format) {
    case 'path':
      return parsePathLines(lines)
    case 'indent':
      return parseIndentLines(lines)
    case 'number':
      return parseNumberLines(lines)
    case 'flat':
      return parseFlatLines(lines)
    default:
      return parseByFormat(lines, detectBulkFormat(lines))
  }
}

function countNodes(nodes) {
  let n = 0
  for (const node of nodes) {
    n += 1
    if (node.children?.length) n += countNodes(node.children)
  }
  return n
}

function maxDepth(nodes, d = 1) {
  if (!nodes?.length) return 0
  return Math.max(...nodes.map((n) => (n.children?.length ? maxDepth(n.children, d + 1) : d)))
}

export function buildExistingCategoryMap(tree, parentId = null, map = new Map()) {
  for (const node of tree || []) {
    const key = `${parentId ?? 'root'}::${node.name}`
    map.set(key, node.id)
    if (node.children?.length) buildExistingCategoryMap(node.children, node.id, map)
  }
  return map
}

function annotatePreview(nodes, existingMap, parentId = null) {
  return nodes.map((node) => {
    const key = `${parentId ?? 'root'}::${node.name}`
    const exists = existingMap.has(key)
    const existingId = exists ? existingMap.get(key) : null
    return {
      name: node.name,
      exists,
      status: exists ? 'exists' : 'new',
      children: annotatePreview(node.children || [], existingMap, existingId),
    }
  })
}

function countPreview(nodes) {
  let total = 0
  let newCount = 0
  let existsCount = 0
  function walk(list) {
    for (const n of list) {
      total++
      if (n.exists) existsCount++
      else newCount++
      if (n.children?.length) walk(n.children)
    }
  }
  walk(nodes)
  return { total, newCount, existsCount }
}

export const bulkCategoryPlaceholder = `每行一个章节，支持以下写法：

【路径】用 / 分隔层级
代数
代数/一元方程
代数/一元方程/基础练习

【缩进】行首 2 个空格降一级
代数
  一元方程
  二元方程
几何

【编号】数字层级
1. 代数
1.1 一元方程
1.2 二元方程
2. 几何`

export function parseBulkCategories(text, format = 'auto', existingTree = []) {
  const lines = String(text || '').split(/\r?\n/)
  const resolvedFormat = format === 'auto' ? detectBulkFormat(lines) : format
  const parsed = parseByFormat(lines, resolvedFormat)
  const existingMap = buildExistingCategoryMap(existingTree)
  const preview = annotatePreview(parsed, existingMap)
  const stats = countPreview(preview)

  const warnings = []
  if (!lines.some((l) => l.trim())) {
    warnings.push('请输入至少一行章节名称')
  }
  if (parsed.length === 0 && lines.some((l) => l.trim())) {
    warnings.push('未能识别有效章节，请检查格式或切换识别方式')
  }

  return {
    format: resolvedFormat,
    formatLabel: { auto: '自动', path: '路径', indent: '缩进', number: '编号', flat: '平铺' }[resolvedFormat],
    preview,
    stats: {
      ...stats,
      topLevel: preview.length,
      maxDepth: maxDepth(parsed),
      parseTotal: countNodes(parsed),
    },
    warnings,
    canSubmit: stats.newCount > 0 && warnings.length === 0,
  }
}

export async function applyBulkCategories(subjectId, previewNodes, existingTree, createCategoryFn) {
  const existingMap = buildExistingCategoryMap(existingTree)
  let created = 0
  let skipped = 0

  async function walk(nodes, parentId = null) {
    for (const node of nodes) {
      const key = `${parentId ?? 'root'}::${node.name}`
      let id = existingMap.get(key)
      if (id) {
        skipped++
      } else {
        const { data } = await createCategoryFn({
          subject_id: subjectId,
          parent_id: parentId,
          name: node.name,
        })
        id = data.id
        existingMap.set(key, id)
        created++
      }
      if (node.children?.length) await walk(node.children, id)
    }
  }

  await walk(previewNodes)
  return { created, skipped }
}
