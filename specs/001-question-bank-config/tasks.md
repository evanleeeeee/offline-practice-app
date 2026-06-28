# Tasks: 题库模块完善（001-question-bank-config）

**Input**: Design documents from `specs/001-question-bank-config/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md, quickstart.md

**Organization**: 按用户故事分组；US2/US3 共用 `QuestionForm.vue`，按依赖顺序排列。

## Format: `[ID] [P?] [Story] Description`

---

## Phase 1: Setup（共享准备）

**Purpose**: 安装依赖、确认目录结构

- [x] T001 在 `frontend/package.json` 添加 TipTap/KaTeX/lowlight/uuid 依赖并运行 `npm install`
- [x] T002 [P] 确认 `data/attachments/` 目录在 `backend/config.py` 的 `ATTACHMENTS_DIR` 中已定义（无需改则标记完成）
- [x] T003 [P] 在 `frontend/src/styles/` 添加 KaTeX CSS 引入占位（`theme.css` 或 `main.js` import katex.min.css）

---

## Phase 2: Foundational（阻塞性基础 — 必须先完成）

**Purpose**: 数据库迁移、Schema 扩展、Seed、附件 API — 所有用户故事依赖此阶段

**⚠️ CRITICAL**: Phase 3+ 不得开始，直到本阶段 Checkpoint 通过

- [x] T004 在 `backend/database.py` 实现 `run_migrations()`：SQLite ALTER 添加 `questions.content_format`、`question_options.is_correct`
- [x] T005 在 `backend/models/question.py` 添加 `content_format` 列与 `QuestionOption.is_correct` 列映射
- [x] T006 在 `backend/schemas/question.py` 添加 `FillAnswer`、`OptionSchema.is_correct`、`content_format` 及题目校验用 Pydantic validator
- [x] T007 新建 `backend/services/seed.py` 实现四默认科目幂等 seed，并在 `backend/main.py` lifespan 中调用
- [x] T008 新建 `backend/api/attachments.py`：`POST /api/attachments/upload`（≤5MB 白名单）与 `GET /api/attachments/{filename}`
- [x] T009 在 `backend/main.py` 注册 attachments router
- [x] T010 扩展 `backend/api/subjects.py`：`PUT /api/subjects/{id}`、`PUT/DELETE /api/subjects/categories/{id}`、删除守卫、`POST /api/subjects/seed-defaults`
- [x] T011 在 `backend/services/question_service.py` 添加 `_derive_answer_from_options()`、`_validate_fill_answer()` 骨架（供后续 US3/US5 完善）
- [x] T012 在 `frontend/src/api/index.js` 添加 taxonomy（subject/category CRUD）与 `uploadAttachment(file)` API 封装

**Checkpoint**: 后端启动无报错；`curl /api/subjects/seed-defaults` 返回四科目；迁移列存在

---

## Phase 3: User Story 1 — 配置科目与章节树（Priority: P1）🎯 MVP

**Goal**: 独立「科目章节」配置页，树形 CRUD，删除有题拦截

**Independent Test**: quickstart 场景 1 — 建章节、刷新保留、有题不可删

### Implementation

- [x] T013 [US1] 新建 `frontend/src/views/TaxonomyConfig.vue`：左侧科目列表 + 右侧 el-tree 章节，支持增删改
- [x] T014 [US1] 在 `frontend/src/router/index.js` 添加路由 `/taxonomy` → `TaxonomyConfig.vue`
- [x] T015 [US1] 在 `frontend/src/App.vue` 侧栏添加「科目章节」菜单项与页面 meta 标题
- [x] T016 [US1] 完善 `backend/api/subjects.py` DELETE subject 题目数守卫与错误消息（中文）
- [x] T017 [US1] 在 `TaxonomyConfig.vue` 对接 API：创建/重命名/删除科目与章节，删除失败 ElMessage 提示

**Checkpoint**: 仅 US1 可独立验收（quickstart 场景 1）

---

## Phase 4: User Story 2 — 五种题型与章节选择（Priority: P1）

**Goal**: 新增/编辑题目可选科目章节树、支持 single/multiple/judge/fill/short

**Independent Test**: quickstart 场景 5 — 五种题型各保存 1 道（fill 暂可 plain，US5 后完善）

### Implementation

- [x] T018 [US2] 重构 `frontend/src/views/QuestionForm.vue`：科目 el-select + `el-tree-select` 章节（展示层级路径）
- [x] T019 [US2] 在 `QuestionForm.vue` 题型下拉增加「问答」(short)，与 `backend/schemas/question.py` 的 `QuestionType` 对齐
- [x] T020 [US2] 在 `QuestionForm.vue` 按题型切换表单区块：judge→对/错 radio；short→答案 textarea；fill→占位（US5 接入）
- [x] T021 [US2] 在 `backend/services/question_service.py` 的 create/update 中校验 `category_id` 存在且题型合法
- [x] T022 [US2] 在 `frontend/src/views/Questions.vue` 题型筛选/展示增加「问答」标签映射
- [x] T023 [US2] 科目下无章节时 `QuestionForm.vue` 禁用保存并提示先配置章节

**Checkpoint**: 五种题型可保存并在列表可见（fill 可先单空 plain）

---

## Phase 5: User Story 3 — 选项勾选正确答案（Priority: P1）

**Goal**: 单选/多选在选项行勾选正确答案，保存/回显/判分正确

**Independent Test**: quickstart 场景 2

### Implementation

- [x] T024 [US3] 在 `QuestionForm.vue` 单选/多选选项行添加「正确答案」checkbox；单选互斥逻辑
- [x] T025 [US3] 在 `backend/schemas/question.py` 的 `OptionSchema` 暴露 `is_correct` 到 `QuestionOut`
- [x] T026 [US3] 在 `backend/services/question_service.py` 的 `_set_options()` 持久化 `is_correct`；create/update 校验 single 恰一个、multiple 至少一个
- [x] T027 [US3] 在 `question_service.py` create/update 时从 `is_correct` 派生 `answer` 字段（`B` / `A,C`）兼容旧判分
- [x] T028 [US3] 在 `QuestionForm.vue` 编辑加载时将旧 `answer` 文本映射为 `options[].is_correct` 勾选状态
- [x] T029 [US3] 在 `backend/services/exam_engine.py` 的 `check_answer()` 优先用 `options.is_correct` 构建正确答案集（fallback 旧 answer 字段）

**Checkpoint**: 单选/多选勾选保存与刷题判分正确

---

## Phase 6: User Story 4 — 富文本编辑（Priority: P2）

**Goal**: 题干/选项/答案/解析支持 TipTap：图片、代码块、公式

**Independent Test**: quickstart 场景 4

### Implementation

- [x] T030 [P] [US4] 新建 `frontend/src/components/RichTextEditor.vue`：TipTap 封装、工具栏（加粗、列表、图片、代码块、公式）
- [x] T031 [P] [US4] 新建 `frontend/src/components/RichTextViewer.vue`：只读渲染 TipTap JSON + KaTeX
- [x] T032 [US4] 在 `RichTextEditor.vue` 图片按钮调用 `uploadAttachment` 并插入 `/api/attachments/{filename}` URL
- [x] T033 [US4] 新建 `frontend/src/utils/tiptap.js`：`plainToTiptap(text)`、`extractPlainText(doc)` 工具函数
- [x] T034 [US4] 在 `QuestionForm.vue` 将 stem、analysis、选项 content、short 答案替换为 `RichTextEditor`（fill 题干用带扩展槽的编辑器，US5 接入 fillBlank）
- [x] T035 [US4] 在 `frontend/src/components/QuestionRenderer.vue` 用 `RichTextViewer` 渲染 stem/analysis/选项内容
- [x] T036 [US4] 在 `question_service.py` 保存时设置 `content_format='tiptap'`；plain 遗留题编辑后升级

**Checkpoint**: 含图片/代码/公式题目保存、回显、刷题展示一致

---

## Phase 7: User Story 5 — 填空内联节点 + JSON 答案（Priority: P1）

**Goal**: 「插入填空」→ 题干「填空n」标签 + 答案子字段；structured JSON 存储；刷题逐空判分

**Independent Test**: quickstart 场景 3

### Implementation

- [x] T037 [P] [US5] 新建 `frontend/src/components/FillBlankExtension.js`：TipTap `fillBlank` atom inline 节点 + `insertFillBlank` 命令（稳定 uuid id）
- [x] T038 [US5] 在 `RichTextEditor.vue` 集成功 `FillBlankExtension` 与「插入填空」工具栏按钮（仅 fill 题型题干启用）
- [x] T039 [US5] 新建 `frontend/src/components/FillAnswerFields.vue`：监听 editor 文档同步 blanks 列表；删节点按 id 移除答案并重排 label
- [x] T040 [US5] 在 `QuestionForm.vue` fill 题型：题干用扩展编辑器 + `FillAnswerFields`；保存 `answer` 为 FillAnswer JSON
- [x] T041 [US5] 在 `backend/services/question_service.py` 实现 `_validate_fill_answer(stem, answer_json)`：id 集合一致、每空非空
- [x] T042 [US5] 在 `QuestionForm.vue` 无填空标签时阻止保存并提示「请至少插入一个填空」
- [x] T043 [US5] 在 `QuestionRenderer.vue` fill 模式：解析 stem 中 fillBlank → 内联 el-input；收集 `{blank-id: value}` JSON 作为 user_answer
- [x] T044 [US5] 在 `backend/services/exam_engine.py` 扩展 `check_answer()` fill 分支：逐 id 比对 plain text（trim + lower）
- [x] T045 [US5] 在 `frontend/src/utils/tiptap.js` 添加 `collectFillBlankNodes(doc)` 供 Editor/Renderer 共用

**Checkpoint**: quickstart 场景 3 全部通过（SC-007）

---

## Phase 8: Polish & Cross-Cutting（收尾）

**Purpose**: 旧数据兼容、文档、构建验证

- [x] T046 在 `QuestionForm.vue` 实现旧 fill 题 `answer` 的 `||` 拆分预填 FillAnswer + ElMessage 提示补插题干空位
- [x] T047 [P] 更新 `docs/PRD/04-data-model.md`：content_format、is_correct、FillAnswer JSON
- [x] T048 [P] 更新 `docs/PRD/06-ui-pages.md`：/taxonomy 路由与 QuestionForm 交互说明
- [x] T049 按 `specs/001-question-bank-config/quickstart.md` 执行全场景手动验收并修复遗漏
- [x] T050 运行 `build.bat` 确认 `backend/static/` 构建成功，分发包可启动

---

## Dependencies & Execution Order

### Phase Dependencies

```text
Phase 1 (Setup) → Phase 2 (Foundational) → Phase 3 (US1)
                                        → Phase 4 (US2) → Phase 5 (US3)
                                        → Phase 6 (US4) → Phase 7 (US5)
                                        → Phase 8 (Polish)
```

### User Story Dependencies

| Story | 依赖 | 说明 |
|-------|------|------|
| US1 | Phase 2 | 无其他 story 依赖 |
| US2 | Phase 2, 建议 US1 | 章节树数据来自 taxonomy |
| US3 | US2 | 同在 QuestionForm，需题型区块存在 |
| US4 | US2 | 替换 QuestionForm/Renderer 内容控件 |
| US5 | US4 | fillBlank 是 RichTextEditor 扩展 |

### Parallel Opportunities

- **Phase 1**: T002 ∥ T003
- **Phase 2**: T008 ∥ T010（不同文件，T004–T007 需顺序）
- **Phase 6**: T030 ∥ T031
- **Phase 7**: T037 ∥ T045（FillBlankExtension 与 utils 可并行）

### Parallel Example: Phase 6

```bash
# 可同时进行：
T030 RichTextEditor.vue
T031 RichTextViewer.vue
# 完成后：
T032 图片上传集成
T034 QuestionForm 接入
```

---

## Implementation Strategy

### MVP First（推荐）

1. Phase 1 + 2（基础）
2. Phase 3（US1 科目章节）→ **停步验收**
3. Phase 4 + 5（US2 + US3 题目录入与勾选）→ 验收
4. Phase 6 + 7（US4 + US5 富文本与填空）→ 验收
5. Phase 8 收尾

### 单会话 Implement 顺序

按 T001→T050 顺序执行；`QuestionForm.vue` 在 T018、T024、T034、T040 会多次迭代，属预期行为。

---

## Notes

- spec 未要求自动化测试；验收以 quickstart.md 为准
- `[P]` 表示不同文件、无未完成前置时可并行
- 实现时遵循 `.cursor/skills/design-taste-frontend/SKILL.md` 做 UI 微调
