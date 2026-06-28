# Spec Kit 开发指南

本项目使用 [GitHub Spec Kit](https://github.com/github/spec-kit) 进行 **Spec-Driven Development（规格驱动开发）**。AI 在 Cursor 中开发新功能时，应遵循本文流程，而非直接大规模改代码。

## 已配置内容

| 路径 | 说明 |
|------|------|
| `.specify/memory/constitution.md` | 项目宪法（治理原则） |
| `.specify/templates/` | spec / plan / tasks 模板 |
| `.specify/scripts/powershell/` | 创建 feature 目录等脚本 |
| `.cursor/skills/speckit-*/` | Cursor Agent 斜杠命令（Skills） |
| `.cursor/rules/speckit-workflow.mdc` | 始终生效的工作流规则 |
| `specs/000-local-quiz-app/` | 棕地基线（对应当前 MVP / PRD） |

## 标准流程

```mermaid
flowchart LR
  A["/speckit-constitution"] --> B["/speckit-specify"]
  B --> C["/speckit-clarify"]
  C --> D["/speckit-plan"]
  D --> E["/speckit-tasks"]
  E --> F["/speckit-analyze"]
  F --> G["/speckit-implement"]
  G --> H["/speckit-converge"]
```

1. **Constitution** — 项目原则（已初始化，重大变更时再更新）
2. **Specify** — 用自然语言描述**要什么、为什么**（不写技术栈）
3. **Clarify** — 结构化澄清歧义（推荐在 plan 之前）
4. **Plan** — 确定技术方案、文件路径、数据模型
5. **Tasks** — 生成有序、可验收的任务列表
6. **Analyze**（可选）— 检查 spec/plan/tasks 一致性
7. **Implement** — 严格按 `tasks.md` 实现
8. **Converge**（可选）— 评估剩余工作并补充任务

## 在 Cursor 中使用

在 **Agent 模式**下输入斜杠命令，例如：

```
/speckit-specify 添加收藏夹功能：用户可以收藏题目，并在独立页面复习收藏题
```

随后按提示继续 `/speckit-clarify`、`/speckit-plan`、`/speckit-tasks`、`/speckit-implement`。

Skills 位于 `.cursor/skills/`，Cursor 会自动加载。若命令未出现，确认 Agent 模式已开启并重启 Cursor。

## 棕地 vs 新功能

- **棕地基线**：`specs/000-local-quiz-app/` 从现有 `docs/PRD/` 迁移，描述当前 MVP 范围。
- **新功能**：每次迭代用 `/speckit-specify` 创建新目录，如 `specs/001-favorites/`。
- **产品全貌**：仍以 `docs/PRD/` 为准；`specs/` 只描述**单次迭代**的范围与验收。

## 与 PRD 的关系

| 文档 | 层级 | 何时更新 |
|------|------|----------|
| `docs/PRD/` | 产品级 | 产品范围、数据模型、导入格式变更 |
| `specs/<feature>/` | 功能迭代级 | 每个 feature 的 specify/plan/tasks |
| `.specify/memory/constitution.md` | 治理级 | 开发原则、技术约束变更 |

## 维护 Spec Kit 文件

### 重新生成 Cursor Skills

修改 `.specify/templates/commands/` 后：

```powershell
python scripts/setup-speckit-skills.py
```

### 安装官方 CLI（可选）

需要 **Python 3.11+** 与 [uv](https://docs.astral.sh/uv/)：

```powershell
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@v0.11.9
cd f:\本地刷题软件
specify integration upgrade cursor-agent --force
```

当前环境（Python 3.10、无 git）已**手动对齐** Spec Kit v0.11.9 的 Cursor 集成，日常使用 Cursor Skills 即可，无需 CLI。

## 参考链接

- [Spec Kit 仓库](https://github.com/github/spec-kit)
- [Spec-Driven Development 方法论](https://github.com/github/spec-kit/blob/main/spec-driven.md)
- [支持的 AI 集成](https://github.com/github/spec-kit/blob/main/docs/reference/integrations.md)
