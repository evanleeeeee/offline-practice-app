# Research: 001-question-bank-config

**Date**: 2026-06-28

## R1 — 富文本编辑器选型

**Decision**: 采用 **TipTap 2.x**（`@tiptap/vue-3` + `@tiptap/starter-kit`）作为唯一富文本内核。

**Rationale**:
- 原生 Vue 3 组合式 API 支持，与现有技术栈一致。
- 基于 ProseMirror，支持**自定义 inline atom 节点**（填空标签），满足 FR-013～FR-015。
- 文档 JSON 可直接序列化存储，符合「structured JSON」要求。
- 社区扩展覆盖 Image、CodeBlock、Mathematics（KaTeX）。

**Alternatives considered**:
| 方案 | 放弃原因 |
|------|----------|
| Quill | 自定义 Blot 可行但 Vue 3 集成与 atom 控制较 TipTap 繁琐 |
| wangEditor | 偏 WYSIWYG HTML，内联不可编辑空位节点定制成本高 |
| 纯 HTML contenteditable | 维护成本极高，粘贴与 XSS 风险大 |

---

## R2 — 富文本与填空答案存储格式

**Decision**:

| 字段 | 格式 | 说明 |
|------|------|------|
| `questions.stem` | TipTap JSON 字符串 | 含 `fillBlank` 节点；旧纯文本自动包为 `{type:'doc',content:[{type:'paragraph',content:[{type:'text',text:'...'}]}]}` |
| `questions.analysis` | TipTap JSON 字符串 | 同上，可为空 |
| `questions.answer` | **按题型分治** | 见下表 |
| `question_options.content` | TipTap JSON 字符串 | 选择/判断题选项富文本 |
| `question_options.is_correct` | `BOOLEAN` 新列 | 单选/多选正确答案来源 |
| `questions.content_format` | `VARCHAR` 新列，默认 `tiptap` | 值：`plain`（遗留）\| `tiptap` |

**`answer` 字段 structured JSON 约定**:

```jsonc
// 填空 fill
{"type":"fill","blanks":[{"id":"blank-1","index":1,"answer":"标准答案"}]}

// 问答 short — answer 可为 TipTap JSON 字符串或嵌套在 extra
{"type":"short","answer":"..."}  // 简化为 stem 同格式的 JSON 字符串存 answer 列

// 判断 judge — 保持 plain
"对"

// 单选/多选 — 保留 plain 兼容 "B" / "A,C"，由 is_correct 派生
```

填空 `blanks[].answer` 第一版存**纯文本字符串**；若含公式则存 TipTap JSON 子文档字符串（判分仍 extractPlainText）。

**Rationale**: 用户明确要求填空答案 structured JSON；TipTap JSON 与 `fillBlank.attrs.id` 通过相同 `id` 绑定，删除/重编号在前端编辑器层完成后再提交完整文档。

**Alternatives considered**:
| 方案 | 放弃原因 |
|------|----------|
| HTML + `data-blank-id` | 解析与 XSS 消毒复杂，不如 JSON 节点明确 |
| 独立 `fill_blanks` 表 | 过度拆分；空位顺序由 stem 文档节点顺序决定，答案 JSON 同步即可 |
| 继续 `||` 分隔 | spec 已废弃 |

---

## R3 — 填空内联节点设计

**Decision**: 自定义 TipTap 节点 `fillBlank`：

```json
{
  "type": "fillBlank",
  "attrs": {
    "id": "blank-3",
    "index": 3,
    "label": "填空3"
  }
}
```

- **atom**: `true`，**inline**: `true`，用户不可在标签内编辑文字。
- 插入命令：`insertFillBlank` — 扫描文档现有节点取 max(index)+1，生成 `id=blank-{n}`。
- 删除节点时触发 `onUpdate` → 同步答案区 state → 重编号所有 `fillBlank` 的 `index`/`label`/`id`（id 稳定用 `blank-{uuid短码}` 更好，label 显示「填空n」）。

**最终采用**: `id` 使用 **`blank-{uuid4前8位}`** 持久化，**`index`/`label` 仅展示用**并在重排时更新；答案 JSON 以 **`id` 为键**关联，避免重编号丢答案。

**Rationale**: spec 要求删除中间空位后答案迁移；稳定 `id` 比重编号 `blank-1` 更安全。

---

## R4 — 数学公式与代码块

**Decision**:
- **公式**: `katex` + TipTap 扩展（行内 `inlineMath`、块级 `blockMath`），LaTeX 录入。
- **代码块**: `@tiptap/extension-code-block-lowlight`，语言可选（默认 plaintext）。
- **图片**: `@tiptap/extension-image`，`src` 指向 `/api/attachments/{filename}`。

**Rationale**: KaTeX 可离线打包，符合本地优先；与 PRD P2 一致但本 feature 一并纳入题干/解析。

---

## R5 — 图片上传

**Decision**: 新增 `POST /api/attachments/upload`，文件存 `data/attachments/{uuid}.{ext}`，返回 `{ url, filename }`；单文件 ≤ 5MB，MIME 白名单。

**Rationale**: `ATTACHMENTS_DIR` 已在 `config.py` 定义，尚未暴露 API。

---

## R6 — 科目章节配置页

**Decision**: 新路由 `/taxonomy`，页面 `TaxonomyConfig.vue`；侧栏「题库」下或独立菜单项「科目章节」（与题库并列）。

**API 补全**:
- `PUT /api/subjects/{id}` — 重命名/排序
- `PUT /api/subjects/categories/{id}` — 重命名/移动/排序
- `DELETE /api/subjects/categories/{id}` — 带题目数校验
- `GET /api/subjects/seed-defaults` 或 startup seed — 四默认科目

**Rationale**: 现有 API 仅有 create/list/delete subject，缺 update 与 category update/delete/守卫。

---

## R7 — 旧数据迁移策略

**Decision**: **读时迁移 + 编辑时升级**（不批量改库）：

| 场景 | 行为 |
|------|------|
| 纯文本 stem | 列表/刷题：按 plain 渲染；打开编辑：包为 TipTap doc |
| 选择题 answer=`B` | 编辑时映射 `options[].is_correct` |
| 填空 answer=`a\|\|b` | 编辑时提示插入空位，答案 JSON 预填 blanks；题干无节点则不自动插入（spec 默认） |
| 保存时 | 统一写 `content_format=tiptap` |

**Rationale**: 最小风险；符合 FR-012。

---

## R8 — 判分逻辑

**Decision**: 扩展 `check_answer`：

- **fill**: `user_answer` 传 JSON `{"blank-xxx":"用户填","blank-yyy":"..."}` 或与 `blanks` 数组；逐空 `strip().lower()` 比对 `answer_json.blanks[].answer` 的 plain text。
- **multiple/single**: 优先读 `options.is_correct` 构建 correct set，fallback 旧 `answer` 字段。
- **short**: 不自动判分（返回 None 或人工标记），practice 展示参考答案。

**Rationale**: 与 spec FR-017 及问答题 Assumptions 一致。

---

## R9 — 数据库 schema 变更方式

**Decision**: 在 `init_db()` 后增加 `run_migrations()` 轻量脚本，对 SQLite 执行 `ALTER TABLE` 添加缺失列（`is_correct`, `content_format`）；无 Alembic。

**Rationale**: 项目现状用 `create_all`，不引入新工具链（Constitution III）。
