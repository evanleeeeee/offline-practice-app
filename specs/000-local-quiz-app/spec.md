# Feature Specification: 本地刷题软件 MVP（棕地基线）

**Feature Branch**: `000-local-quiz-app`（文档分支，非强制 git）

**Created**: 2026-06-28

**Status**: Baseline — 自现有 PRD 迁移，作为 Spec Kit 棕地起点

**Input**: 纯本地单用户刷题软件：Excel 批量导入、自由刷题、模拟考试、错题本、数据统计。详见 `docs/PRD/`。

## User Scenarios & Testing

### User Story 1 - Excel 批量导入题库 (Priority: P1)

作为备考用户，我希望从 Excel 一次性导入上千道题，以便快速建立题库而无需逐题手录。

**Why this priority**: 导入是题库规模化的主路径，阻塞所有练习场景。

**Independent Test**: 准备含 100+ 行的标准 Excel，上传后校验预览无误，确认入库后题库列表可检索到新题。

**Acceptance Scenarios**:

1. **Given** 标准模板 Excel，**When** 上传并确认导入，**Then** 题目写入 SQLite 且可按科目/章节筛选。
2. **Given** 含错误行的 Excel，**When** 校验，**Then** 错误行标红并说明原因，正确行可预览。
3. **Given** 1000 行数据，**When** 校验，**Then** 30 秒内完成预览。

---

### User Story 2 - 自由刷题 (Priority: P1)

作为用户，我希望按科目/章节/题型/难度随机抽题练习，答完立即看解析。

**Why this priority**: 日常学习的主力模式。

**Independent Test**: 选择「数学-某章节-单选-10题」开始，答完看解析，会话记录可查。

**Acceptance Scenarios**:

1. **Given** 题库有题，**When** 配置刷题条件并开始，**Then** 随机展示题目并可提交答案。
2. **Given** 提交答案，**When** 查看结果，**Then** 显示对错与解析。
3. **Given** 刷题会话结束，**When** 查看练习记录，**Then** 有题数与正确数统计。

---

### User Story 3 - 模拟考试 (Priority: P2)

作为用户，我希望创建限时试卷、答题卡导航、交卷判分，以检验水平。

**Independent Test**: 创建 60 分钟 50 题考试，交卷后显示分数与错题列表。

**Acceptance Scenarios**:

1. **Given** 固定卷或随机卷配置，**When** 开始考试，**Then** 倒计时运行且答题卡显示进度。
2. **Given** 考试进行中，**When** 交卷，**Then** 计算得分并保存记录。
3. **Given** 答错题目，**When** 交卷后，**Then** 错题进入错题本。

---

### User Story 4 - 错题本复习 (Priority: P2)

作为用户，我希望自动收录错题并支持重做，直到标记掌握。

**Independent Test**: 考试错题出现在错题本，重做后 wrong_count 按规则更新。

**Acceptance Scenarios**:

1. **Given** 练习/考试答错，**When** 交卷或下一题，**Then** 错题自动收录。
2. **Given** 错题列表，**When** 筛选科目/章节并重做，**Then** 可独立练习错题。
3. **Given** 连续答对或手动标记，**When** 标记已掌握，**Then** 从待复习列表移除或降级。

---

### User Story 5 - 数据统计 (Priority: P3)

作为用户，我希望在 Dashboard 查看总题数、正确率、科目对比与练习趋势。

**Independent Test**: 完成若干刷题/考试后，Dashboard 数字与图表与实际操作一致。

**Acceptance Scenarios**:

1. **Given** 已有练习数据，**When** 打开统计页，**Then** 显示总览指标。
2. **Given** 多科目数据，**When** 查看图表，**Then** 科目正确率柱状图正确。
3. **Given** 近 30 天有练习，**When** 查看趋势，**Then** 折线图反映每日练习量。

---

### Edge Cases

- 空题库时刷题/考试：友好提示，不 500 错误。
- Excel 重复导入：需定义去重或跳过策略（见 clarify）。
- 万级题目列表分页：前端分页 + 后端 limit/offset 正常。
- 无 Node 环境：`start.bat` 使用预构建 `backend/static/`。

## Requirements

### Functional Requirements

- **FR-001**: 系统 MUST 支持科目、章节树、题目 CRUD 与分页筛选。
- **FR-002**: 系统 MUST 支持 Excel 模板下载、上传校验、预览、确认入库。
- **FR-003**: 系统 MUST 支持自由刷题（随机抽题 + 即时解析 + 会话记录）。
- **FR-004**: 系统 MUST 支持考试模板（固定/随机卷）、答题、倒计时、交卷判分。
- **FR-005**: 系统 MUST 自动收录错题并支持重做与掌握标记。
- **FR-006**: 系统 MUST 提供 Dashboard 统计（总览、科目、趋势、考试历史）。
- **FR-007**: 系统 MUST 通过 `start.bat` 一键启动，浏览器访问本地服务。

### Key Entities

- Subject, Category, Question, QuestionOption, Tag
- ExamTemplate, ExamRecord, ExamAnswer
- PracticeSession, PracticeAnswer
- WrongBookEntry

## Success Criteria

- **SC-001**: P0 功能清单（`docs/PRD/02-features.md`）验收项全部可手动通过。
- **SC-002**: 1000 行 Excel 校验预览 ≤ 30 秒。
- **SC-003**: 复制 `release/本地刷题软件` 到无 Node 电脑可双击启动使用。

## References

- 产品 PRD：`docs/PRD.md` 及 `docs/PRD/01-07`
- 数据模型：`docs/PRD/04-data-model.md`
- 导入格式：`docs/PRD/05-import-format.md`
- UI 页面：`docs/PRD/06-ui-pages.md`

## Review & Acceptance Checklist

- [x] 用户故事按优先级排列且可独立测试
- [x] 功能需求覆盖 P0 范围
- [x] 成功标准可衡量
- [ ] 后续新功能应新建 `specs/001-xxx/` 而非继续扩写本文档
