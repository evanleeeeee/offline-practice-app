# Implementation Plan: 题库模块完善

**Branch**: `001-question-bank-config` | **Date**: 2026-06-28 | **Spec**: [spec.md](./spec.md)

**Input**: 沿用 FastAPI + Vue3；富文本编辑器需支持内联填空标签节点；填空答案存 structured JSON。

## Summary

在现有棕地代码上完善题库模块：**独立科目章节配置页**、**增强题目表单**（五种题型、选项勾选正确答案）、**TipTap 富文本**（图片/代码/公式）及**自定义 fillBlank 内联节点**，填空标准答案以 structured JSON 存于 `questions.answer`，与题干节点 `id` 绑定。后端扩展 schema 与校验，刷题/考试渲染与判分同步升级，遗留纯文本题读时兼容。

## Technical Context

**Language/Version**: Python 3.10+（后端），Vue 3.5 + Vite 6（前端）  
**Primary Dependencies**: FastAPI, SQLAlchemy, Pydantic, Element Plus, **TipTap 2.x**, **KaTeX**, lowlight  
**Storage**: SQLite `data/quiz.db`；图片 `data/attachments/`  
**Testing**: 手动验收（quickstart.md）；关键校验可补 `pytest` 测 `check_answer` 与 fill JSON validator  
**Target Platform**: Windows 10+ 本地浏览器  
**Project Type**: Web（本地 SPA + REST API）  
**Performance Goals**: 编辑器交互流畅；图片上传 ≤5MB  
**Constraints**: 离线、无 Node 分发、最小依赖增量  
**Scale/Scope**: 5 个用户故事；约 15 个新/改文件

## Constitution Check

*GATE: Phase 0 前 ✅ | Phase 1 设计后 ✅*

| 原则 | 状态 | 说明 |
|------|------|------|
| I. 规格先行 | ✅ | 基于 `specs/001-question-bank-config/spec.md` |
| II. 本地优先 | ✅ | KaTeX/图片本地；无 CDN 硬依赖 |
| III. 最小改动 | ✅ | 扩展现有 models/API/views，不新框架 |
| IV. 可验收 | ✅ | quickstart.md 覆盖 SC-001～SC-007 |
| V. 文档同步 | ✅ | 本 plan + data-model；implement 后更新 PRD/04 |

## Project Structure

### Documentation (this feature)

```text
specs/001-question-bank-config/
├── plan.md              # 本文件
├── research.md          # 技术决策
├── data-model.md        # 数据模型
├── contracts/api.md     # API 契约
├── quickstart.md        # 验收指南
└── tasks.md             # /speckit-tasks 产出
```

### Source Code (变更范围)

```text
backend/
├── api/
│   ├── subjects.py          # 扩展 PUT/DELETE 守卫、category CRUD
│   ├── attachments.py       # 新增：图片上传
│   └── questions.py         # 无路由变更，校验在 service
├── models/question.py       # +content_format, options.is_correct
├── schemas/question.py      # +is_correct, content_format, FillAnswer
├── services/
│   ├── question_service.py  # 校验、answer 派生、迁移 helper
│   ├── exam_engine.py       # check_answer fill/multiple 增强
│   └── seed.py              # 新增：默认四科目
├── database.py              # run_migrations()
└── main.py                  # 注册 attachments router

frontend/src/
├── views/
│   ├── TaxonomyConfig.vue   # 新增：科目章节树配置
│   └── QuestionForm.vue     # 重写：TipTap + 题型分区
├── components/
│   ├── RichTextEditor.vue   # TipTap 封装 + 工具栏
│   ├── FillBlankExtension.js # fillBlank 节点 + insertFillBlank
│   ├── FillAnswerFields.vue  # 填空n 答案子字段联动
│   ├── RichTextViewer.vue   # 刷题/列表只读渲染
│   └── QuestionRenderer.vue # 集成 fill 多空输入
├── router/index.js          # + /taxonomy
├── api/index.js             # taxonomy + upload API
└── App.vue                  # 侧栏菜单

data/attachments/            # 运行时图片
```

**Structure Decision**: 沿用现有 `backend/` + `frontend/` 单体结构；TipTap 相关逻辑集中在 `components/`，避免 views 膨胀。

## Implementation Phases

### Phase 1 — 数据层与 API 基础（Story 1 后端）

1. `run_migrations()`: `questions.content_format`, `question_options.is_correct`
2. `seed.py`: 启动时幂等 seed 四科目
3. 扩展 `subjects.py`: PUT subject, PUT/DELETE category + 题目数守卫
4. `attachments.py`: upload + static serve
5. Pydantic: `FillAnswer`, `OptionSchema.is_correct`, 题目 create/update 校验

### Phase 2 — 科目章节配置页（Story 1 前端）

1. `TaxonomyConfig.vue`: 左科目列表 + 右 el-tree 章节
2. 增删改章节、科目；删除错误提示
3. 路由 `/taxonomy`，侧栏入口「科目章节」

### Phase 3 — 题目表单：分类 + 题型 + 选项勾选（Story 2、3）

1. `QuestionForm.vue`: el-tree-select 章节；题型切换 five types
2. 单选/多选：选项行 checkbox `is_correct`；单选互斥
3. 判断：对/错 radio；问答：RichTextEditor 答区
4. 保存时后端从 `is_correct` 派生 `answer` 字段（兼容旧判分）

### Phase 4 — TipTap 富文本（Story 4）

1. 安装依赖：`@tiptap/vue-3`, `@tiptap/starter-kit`, `@tiptap/extension-image`, `@tiptap/extension-code-block-lowlight`, `katex`
2. `RichTextEditor.vue`: 工具栏（加粗、列表、图片、代码块、公式）
3. `RichTextViewer.vue`: 只读渲染 + KaTeX
4. 图片上传走 `/api/attachments/upload`
5. 选项 content、analysis 接入 RichTextEditor

### Phase 5 — 填空内联节点 + JSON 答案（Story 5）

1. `FillBlankExtension.js`: atom inline 节点，`insertFillBlank` 命令
2. `FillAnswerFields.vue`: 监听 editor 文档 → 同步 blanks 列表；删节点 → 按 **稳定 id** 移除答案项并重排 label
3. 保存：`stem`=TipTap JSON，`answer`=FillAnswer JSON
4. 服务端校验 id 集合一致
5. `QuestionRenderer.vue`: fill 模式解析 stem 中 fillBlank → 内联 input；提交 JSON user_answer
6. `exam_engine.check_answer`: 逐空判分

### Phase 6 — 兼容与收尾

1. 读 plain stem → 前端 `plainToTiptap()`；编辑保存升级 `content_format`
2. 旧选择题 answer → `is_correct` 映射
3. 旧 fill `||` → FillAnswer blanks 预填 + ElMessage 提示补插空位
4. 更新 `docs/PRD/04-data-model.md`、`06-ui-pages.md`
5. `build.bat` 验证分发包

## Key Design Details

### fillBlank 节点 ↔ 答案 JSON 绑定

```
题干 TipTap doc
  └─ fillBlank { id: "blank-7f3a", index: 1, label: "填空1" }
  └─ fillBlank { id: "blank-9c2b", index: 2, label: "填空2" }

answer 列
  {"type":"fill","blanks":[
    {"id":"blank-7f3a","index":1,"answer":"光合作用"},
    {"id":"blank-9c2b","index":2,"answer":"叶绿体"}
  ]}
```

重排 label（填空1、填空2）时 **不改 id**，答案不丢失。

### 前端依赖清单（package.json 新增）

```json
"@tiptap/vue-3": "^2.x",
"@tiptap/starter-kit": "^2.x",
"@tiptap/extension-image": "^2.x",
"@tiptap/extension-code-block-lowlight": "^2.x",
"@tiptap/extension-placeholder": "^2.x",
"katex": "^0.16.x",
"lowlight": "^3.x",
"uuid": "^9.x"
```

数学公式扩展若 TipTap 官方 mathematics 与 Vue3 有摩擦，可在 `research.md` R4 备选：行内用 `code` + KaTeX 渲染 hook，implement 时择一。

## Complexity Tracking

无 Constitution 违规需 justification。TipTap 为 spec 明确要求之能力，属必要复杂度。

## Artifacts Generated

| 文件 | 状态 |
|------|------|
| [research.md](./research.md) | ✅ |
| [data-model.md](./data-model.md) | ✅ |
| [contracts/api.md](./contracts/api.md) | ✅ |
| [quickstart.md](./quickstart.md) | ✅ |
| tasks.md | ✅ `/speckit-tasks` + Phase 1–3 部分 implement |

## Next Step

运行 `/speckit-tasks` 生成可执行任务列表，然后 `/speckit-implement`。
