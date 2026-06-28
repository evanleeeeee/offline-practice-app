<!--
SYNC IMPACT REPORT
Version change: (none) → 1.0.0
Bump rationale: 首次为「本地刷题软件」项目确立 Spec Kit 治理原则（棕地项目基线）。
Templates reviewed:
  ✅ .specify/templates/plan-template.md — Constitution Check 门控仍适用
  ✅ .specify/templates/spec-template.md — 无冲突
  ✅ .specify/templates/tasks-template.md — 任务分类兼容
-->

# 本地刷题软件 Constitution

本项目是一款**纯本地、单用户**的刷题学习工具。所有 AI 辅助开发 MUST 以规格文档为单一事实来源，遵循 Spec-Driven Development（Spec Kit）流程，并在实现时遵守下列原则。

## Core Principles

### I. 规格先行（Spec-First）

- 新功能 MUST 先走 Spec Kit 流程：`constitution` → `specify` → `clarify`（可选）→ `plan` → `tasks` → `implement`。
- 功能规格写入 `specs/<feature>/spec.md`；技术方案写入同目录 `plan.md`；任务分解写入 `tasks.md`。
- 现有 `docs/PRD/` 为产品级参考；具体功能迭代以 `specs/` 下对应 feature 目录为准。
- 不得跳过 `plan.md` / `tasks.md` 直接大规模改代码（紧急 bugfix 除外，事后补文档）。

**Rationale:** 单用户项目也需要可回溯的需求与验收标准，避免「凭感觉改代码」。

### II. 本地优先与简单可维护

- 全部数据存储在本地 SQLite（`data/quiz.db`）；MUST NOT 引入账号、云同步、外网依赖。
- 目标用户机器通过 `start.bat` 一键启动；分发包 MUST NOT 要求 Node.js。
- 优先复用现有 FastAPI + Vue 3 + Element Plus 架构；避免引入新框架或重量级依赖。
- 变更 MUST 保持「单用户、无认证、无多租户」假设。

**Rationale:** 产品定位是离线备考工具，复杂度是最大敌人。

### III. 最小改动与现有约定

- 实现 MUST 先读周边代码，匹配命名、目录结构与错误处理方式。
- 只做任务要求的 diff；不重构、不「顺手优化」无关代码。
- 后端 API 遵循现有 `backend/routers/` 模式；前端页面遵循 `frontend/src/views/` 与 Element Plus 组件用法。
- UI 改动 SHOULD 参考 `.cursor/skills/design-taste-frontend/` 的设计规范。

**Rationale:** 棕地项目的一致性比「理想架构」更重要。

### IV. 可验收的用户价值

- 每条用户故事 MUST 有独立验收场景（Given/When/Then 或明确检查清单）。
- P0 功能 MUST 在 spec 中标注优先级；implement 阶段按 P1→P2→P3 增量交付。
- 导入、刷题、考试、错题本、统计等核心路径 MUST 有端到端可手动验证的步骤。
- 性能目标：万级题目导入校验预览在 30 秒内（见 PRD）。

**Rationale:** 刷题软件的价值在「能刷、能考、能复习」，验收必须贴近真实使用。

### V. 文档与代码同步

- 行为变更 MUST 同步更新：`specs/<feature>/` Artifacts、`docs/PRD/`（若影响产品范围）、以及 `README.md`（若影响启动/打包）。
- 数据库 schema 变更 MUST 更新 `docs/PRD/04-data-model.md` 或 feature 内 `data-model.md`。
- Excel 导入格式变更 MUST 更新 `docs/PRD/05-import-format.md`。

**Rationale:** 文档滞后会导致下次 AI 会话或本人维护时产生错误假设。

## 技术约束

| 层级 | 选型 | 说明 |
|------|------|------|
| 后端 | FastAPI + SQLAlchemy + SQLite | 端口默认 8765 |
| 前端 | Vue 3 + Vite + Element Plus + ECharts | 构建产物输出到 `backend/static/` |
| 分发 | `build.bat` → `pack.bat` → `release/` | 便携式 Python 可选 |

- 开发机：Python 3.10+、Node 18+（仅构建前端时需要）。
- 生产/分发：仅 `start.bat`，自动配置 Python 虚拟环境。

## 开发工作流

1. **新功能**：在 Cursor 中使用 `/speckit-specify <描述>` 创建 `specs/NNN-feature/`。
2. **澄清**：`/speckit-clarify`（plan 之前，有歧义时必做）。
3. **方案**：`/speckit-plan` 填写技术栈与文件路径（默认可引用本仓库现有结构）。
4. **任务**：`/speckit-tasks` 生成可执行任务列表。
5. **分析**（可选）：`/speckit-analyze` 检查 spec/plan/tasks 一致性。
6. **实现**：`/speckit-implement` 按 tasks.md 顺序执行。
7. **收尾**（可选）：`/speckit-converge` 评估剩余工作。

PowerShell 辅助脚本位于 `.specify/scripts/powershell/`（Windows 默认）。

## Governance

- 本 Constitution 优先于临时约定；与其冲突的 implement 请求 MUST 先 amend constitution 或调整 spec/plan。
- 修订须更新文首 Sync Impact Report、递增版本号，并检查模板一致性。
- AI Agent 在 plan 阶段 MUST 填写 Constitution Check，逐条对照上述原则。

**Version**: 1.0.0 | **Ratified**: 2026-06-28 | **Last Amended**: 2026-06-28
