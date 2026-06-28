# 本地刷题软件 — 产品需求文档（PRD）

> **文档版本**：v0.1.0  
> **最后更新**：2026-06-28  
> **维护约定**：任何功能新增/修改，先更新本目录对应章节，再写代码。

## 产品概述

纯本地、单用户的刷题学习软件，支持上万题批量导入，覆盖语文、英语、数学、计算机等科目。核心闭环：**导入 → 刷题 → 模拟考 → 错题复习 → 统计分析**。

## 技术架构

- **后端**：FastAPI + SQLAlchemy + SQLite
- **前端**：Vue 3 + Vite + Element Plus + ECharts
- **运行**：`start.bat` 启动本地服务，浏览器访问 `http://127.0.0.1:8765`

## 文档索引

| 文档 | 说明 |
|------|------|
| [01-overview.md](./PRD/01-overview.md) | 背景、目标用户、使用场景、设计原则 |
| [02-features.md](./PRD/02-features.md) | 完整功能清单（P0/P1/P2 优先级与验收标准） |
| [03-user-flows.md](./PRD/03-user-flows.md) | 核心用户流程 |
| [04-data-model.md](./PRD/04-data-model.md) | 数据表、字段、枚举、关系 |
| [05-import-format.md](./PRD/05-import-format.md) | Excel/Word/JSON 导入规范 |
| [06-ui-pages.md](./PRD/06-ui-pages.md) | 页面路由与关键交互 |
| [07-changelog.md](./PRD/07-changelog.md) | 需求变更记录 |

## 版本规划

| 版本 | 范围 | 目标 |
|------|------|------|
| v0.1 | P0 MVP | 题库 CRUD、Excel 导入、自由刷题、固定卷考试、错题本、基础统计 |
| v0.2 | P1 增强 | 收藏/笔记、专项练习、随机组卷、模拟考场、知识点统计 |
| v0.3 | P2 完善 | 间隔重复、每日计划、Word 导入、打印试卷、深色主题 |
