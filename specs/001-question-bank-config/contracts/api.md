# API Contracts: 001-question-bank-config

**Base URL**: `http://127.0.0.1:8765`  
**Date**: 2026-06-28

## 科目与章节

### GET /api/subjects

无变更。返回 `SubjectOut[]`。

### POST /api/subjects

无变更。Body: `{ name, sort_order? }`。

### PUT /api/subjects/{subject_id}

**新增**

```json
// Request
{ "name": "数学", "sort_order": 0 }

// Response 200: SubjectOut
// 400: 科目名重复
// 404: 不存在
```

### DELETE /api/subjects/{subject_id}

**增强**: 若科目下任意章节有关联题目 → `400` `{ "detail": "该科目下仍有题目，无法删除" }`。

### GET /api/subjects/{subject_id}/categories

无变更。返回树形 `CategoryOut[]`。

### POST /api/subjects/categories

无变更。

### PUT /api/subjects/categories/{category_id}

**新增**

```json
// Request
{
  "name": "代数",
  "parent_id": null,
  "sort_order": 0
}

// Response 200: CategoryOut
// 400: 移动导致循环引用 / 同名冲突
```

### DELETE /api/subjects/categories/{category_id}

**新增**

```json
// 200: { "ok": true }
// 400: { "detail": "该章节（含子章节）下仍有 N 道题目" }
// 404: 不存在
```

### POST /api/subjects/seed-defaults

**新增** — 幂等初始化四科目（已存在则跳过）。

```json
// Response 200
{ "created": ["数学", "语文"], "skipped": ["英语", "计算机"] }
```

---

## 附件

### POST /api/attachments/upload

**新增** — `multipart/form-data`，字段 `file`。

```json
// Response 200
{
  "url": "/api/attachments/abc123.png",
  "filename": "abc123.png",
  "size": 102400
}

// 413: 文件过大
// 415: 不支持的类型
```

### GET /api/attachments/{filename}

**新增** — 返回图片二进制，`FileResponse`。

---

## 题目

### POST /api/questions | PUT /api/questions/{id}

**扩展 Request Body**:

```json
{
  "category_id": 1,
  "type": "fill",
  "stem": "{\"type\":\"doc\",\"content\":[...fillBlank...]}",
  "answer": "{\"type\":\"fill\",\"blanks\":[{\"id\":\"blank-a1b2\",\"index\":1,\"answer\":\"北京\"}]}",
  "analysis": "{\"type\":\"doc\",\"content\":[]}",
  "content_format": "tiptap",
  "difficulty": 2,
  "options": [
    {
      "label": "A",
      "content": "{\"type\":\"doc\",...}",
      "sort_order": 0,
      "is_correct": true
    }
  ],
  "tags": ["标签1"]
}
```

**Validation 错误 422**:

```json
{ "detail": "填空题至少需要一个填空位" }
{ "detail": "单选题必须有且仅有一个正确答案" }
{ "detail": "填空答案与题干空位 id 不匹配" }
```

### GET /api/questions/{id}

**扩展 Response** — `QuestionOut` 增加字段:

```json
{
  "content_format": "tiptap",
  "options": [
    { "label": "A", "content": "...", "sort_order": 0, "is_correct": false }
  ]
}
```

`stem`/`analysis`/`options[].content` 原样返回 JSON 字符串；前端负责解析。

---

## 练习/考试判分（行为契约）

### POST /api/practice/sessions/{id}/answer

**fill 题型** `user_answer` 扩展为 JSON 字符串:

```json
{
  "blank-a1b2": "用户答案1",
  "blank-c3d4": "用户答案2"
}
```

**Response** — `is_correct`: 所有空位均正确才为 `true`（或返回 `{ is_correct, blank_results: {...} }` 扩展，P2 可选）。

### check_answer 内部契约

| type | user_answer | 比对规则 |
|------|-------------|----------|
| single | `"B"` | 与 is_correct 选项 label 或 answer 字段 |
| multiple | `"A,C"` | set 相等 |
| judge | `"对"` | normalize 后相等 |
| fill | JSON object | 逐 id 比对 plain text，ignore case + trim |
| short | any | 不自动判分 → `is_correct=null` |
