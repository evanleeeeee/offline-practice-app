# Data Model: 001-question-bank-config

**Date**: 2026-06-28 | **Spec**: [spec.md](./spec.md)

## 变更摘要

| 表 | 变更 |
|----|------|
| `questions` | 新增 `content_format`；`stem`/`analysis`/`answer` 语义扩展（见 research.md） |
| `question_options` | 新增 `is_correct BOOLEAN DEFAULT 0` |
| `subjects` | 无结构变更；启动 seed 四科目 |
| `categories` | 无结构变更；API 增加删除守卫 |

## 实体

### Subject（科目）— 无表变更

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| name | VARCHAR(64) UNIQUE | 数学/语文/英语/计算机… |
| sort_order | INTEGER | |
| created_at | DATETIME | |

**Seed 数据**: 数学、语文、英语、计算机（`sort_order` 0–3）。

**业务规则**:
- 至少保留 1 个科目。
- 删除前：`COUNT(questions JOIN categories) == 0`。

---

### Category（章节）— 无表变更

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| subject_id | FK → subjects | |
| parent_id | FK → categories NULL | 树形 |
| name | VARCHAR(128) | |
| sort_order | INTEGER | |

**业务规则**:
- 删除前：该节点及子孙节点下无题目。
- 题目必须挂到具体 `category_id`（不允许 null）。

---

### Question（题目）— 扩展

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| category_id | FK | |
| type | VARCHAR(16) | single/multiple/judge/fill/short |
| stem | TEXT | TipTap JSON 或遗留 plain text |
| answer | TEXT | 题型相关：plain 或 JSON（fill 必为 JSON） |
| analysis | TEXT NULL | TipTap JSON 或 plain |
| difficulty | INTEGER 1–3 | |
| **content_format** | VARCHAR(16) DEFAULT 'plain' | `plain` \| `tiptap` |
| extra | JSON NULL | 扩展元数据 |
| created_at / updated_at | DATETIME | |

**题型与 answer 形态**:

| type | answer 存储 | stem 要求 |
|------|-------------|-----------|
| single | plain `B`（可由 is_correct 派生） | 无 fillBlank |
| multiple | plain `A,C` | 无 fillBlank |
| judge | plain `对`/`错` | 无 fillBlank |
| fill | JSON `FillAnswer` | 含 ≥1 个 fillBlank 节点 |
| short | TipTap JSON 或 plain 文本 | 无 fillBlank |

**FillAnswer JSON Schema**:

```typescript
interface FillAnswer {
  type: "fill";
  blanks: Array<{
    id: string;       // 与 fillBlank.attrs.id 一致，如 "blank-a1b2c3d4"
    index: number;    // 展示序号 1..n
    answer: string;   // 标准答案 plain text（或 TipTap JSON 字符串，判分 extract plain）
  }>;
}
```

**Validation（服务端）**:
- fill：`stem` 解析后 fillBlank 节点数 == `blanks.length`，且每个 id 匹配。
- fill：每个 `blanks[].answer` 非空。
- single：恰好 1 个 `is_correct=true`。
- multiple：≥1 个 `is_correct=true`。
- short/judge/fill：不校验 options 的 is_correct。

---

### QuestionOption（选项）— 扩展

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| question_id | FK | |
| label | VARCHAR(4) | A/B/C/D… |
| content | TEXT | TipTap JSON 或 plain |
| sort_order | INTEGER | |
| **is_correct** | BOOLEAN DEFAULT false | 单选/多选 |

---

### Attachment（附件）— 逻辑实体，无独立表

| 属性 | 说明 |
|------|------|
| 路径 | `data/attachments/{uuid}.{ext}` |
| URL | `/api/attachments/{filename}` |
| 约束 | ≤5MB；image/jpeg, png, gif, webp |

---

## 关系图

```mermaid
erDiagram
    Subject ||--o{ Category : has
    Category ||--o{ Category : parent
    Category ||--o{ Question : contains
    Question ||--o{ QuestionOption : has
    Question }o--o{ Tag : tagged
```

## 状态与迁移

| content_format | 含义 |
|----------------|------|
| plain | 遗留数据，stem/answer 为纯文本 |
| tiptap | stem/analysis/options.content 为 TipTap JSON |

迁移触发：用户保存题目时写入 `tiptap`；读取 plain 时前端兼容渲染。
