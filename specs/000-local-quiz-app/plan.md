# Implementation Plan: 本地刷题软件 MVP

**Branch**: `000-local-quiz-app` | **Date**: 2026-06-28 | **Spec**: [spec.md](./spec.md)

## Summary

棕地项目：FastAPI 后端 + Vue 3 前端 + SQLite，单进程本地 Web 应用。前端构建产物嵌入 `backend/static/`，通过 `start.bat` 分发。本 plan 描述**当前架构**与后续 feature 开发时的默认技术决策。

## Technical Context

**Language/Version**: Python 3.10+（后端），Node 18+（仅开发机构建前端）  
**Primary Dependencies**: FastAPI, SQLAlchemy, uvicorn, Vue 3, Vite, Element Plus, ECharts  
**Storage**: SQLite — `data/quiz.db`（开发）/ 分发包内 `data/quiz.db`  
**Testing**: 手动验收为主；关键 API 可补 pytest（非 MVP 阻塞）  
**Target Platform**: Windows 10+ 本地浏览器  
**Project Type**: Web（本地 SPA + REST API）  
**Performance Goals**: 1000 行 Excel 校验 ≤ 30s；列表分页流畅  
**Constraints**: 无网络、无账号、单用户；分发包无 Node  
**Scale/Scope**: 万级题目、4 科目

## Constitution Check

| 原则 | 状态 | 说明 |
|------|------|------|
| I. 规格先行 | ✅ | 本目录为棕地基线；新功能走独立 specs |
| II. 本地优先 | ✅ | SQLite + 本地静态资源 |
| III. 最小改动 | ✅ | 沿用现有 routers/views 结构 |
| IV. 可验收 | ✅ | spec.md 含验收场景 |
| V. 文档同步 | ✅ | PRD 与 specs 互相引用 |

## Project Structure

```text
本地刷题软件/
├── backend/
│   ├── main.py              # FastAPI 入口，托管 SPA
│   ├── config.py            # 路径、数据库配置
│   ├── models/              # SQLAlchemy 模型
│   ├── routers/             # API 路由
│   ├── services/            # 业务逻辑（导入、组卷等）
│   └── static/              # 前端构建产物（build.bat 输出）
├── frontend/
│   └── src/
│       ├── views/           # 页面：Dashboard、题库、刷题、考试…
│       ├── components/      # 题目渲染、通用组件
│       └── styles/theme.css # 全局主题
├── data/quiz.db
├── docs/PRD/                # 产品文档
├── specs/                   # Spec Kit 功能规格
├── .specify/                # Spec Kit 模板与脚本
├── .cursor/skills/          # speckit-* 工作流 skills
├── start.bat / build.bat / pack.bat
└── release/本地刷题软件/     # 可分发目录
```

## Architecture Decisions

1. **单体本地服务**：FastAPI 同时提供 API 与静态文件，避免 CORS 与双进程部署。
2. **SQLite 单文件**：便于备份迁移；SQLAlchemy ORM 与 PRD 数据模型对齐。
3. **前端预构建分发**：目标用户无 Node；开发机 `build.bat` 后打包。
4. **便携式 Python 回退**：`start.bat` + `scripts/ensure-python.ps1` 自动配置环境。

## API 模块（已实现骨架）

| 路由前缀 | 职责 |
|----------|------|
| `/api/subjects`, `/api/categories` | 科目章节 |
| `/api/questions` | 题目 CRUD、搜索 |
| `/api/import` | Excel 导入 |
| `/api/practice` | 自由刷题 |
| `/api/exams` | 考试模板与答题 |
| `/api/wrong-book` | 错题本 |
| `/api/stats` | 统计 |

## Frontend 路由（见 docs/PRD/06-ui-pages.md）

Dashboard → 题库管理 → 导入 → 刷题 → 考试 → 错题本 → 统计

## Development Commands

```powershell
# 启动（用户）
.\start.bat

# 开发后端热重载
.\dev.bat

# 构建前端 → backend/static/
.\build.bat

# 生成分发包
.\pack.bat

# 前端开发服务器（需 Node）
cd frontend; npm install; npm run dev
```

## Complexity Tracking

无 Constitution 违规需 justification。

## Phase 0 — 棕地现状

- [x] 项目骨架、数据库模型、主要 API 与页面骨架
- [x] Excel 导入流程
- [x] Spec Kit 配置（constitution、skills、rules）
- [ ] P0 全量验收（按 `docs/PRD/02-features.md` 逐项勾选）

## Phase 1+ — 新功能开发方式

每个 P1/P2 功能：

1. `/speckit-specify` 创建 `specs/001-feature-name/`
2. `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`

**禁止**在未 spec 的情况下添加大范围功能。

## References

- [data-model 详情](../../docs/PRD/04-data-model.md)
- [导入格式](../../docs/PRD/05-import-format.md)
