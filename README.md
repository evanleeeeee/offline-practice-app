# 本地刷题软件

纯本地、单用户的刷题学习工具。支持 Excel 批量导入、自由刷题、模拟考试、错题本与数据统计。

## 复制到其他电脑使用（推荐流程）

目标电脑**不需要安装 Node.js**，也**不必手动安装 Python**（首次运行会自动配置）。

1. 在本机（开发机）运行 **`build.bat`** — 构建前端到 `backend/static/`
2. 运行 **`pack.bat`** — 生成 `release/本地刷题软件/` 文件夹
3. 将整个 `release/本地刷题软件` 复制到 U 盘或其他电脑
4. 双击 **`start.bat`** 即可使用

`start.bat` 首次运行会自动：
- 检测系统 Python；若无则尝试 winget 安装；仍失败则下载便携式 Python 到 `runtime/`
- 创建虚拟环境并安装依赖
- 启动服务并打开浏览器

## 本机开发

需要安装 [Python 3.10+](https://www.python.org/) 和 [Node.js 18+](https://nodejs.org/)。

```bash
# 后端
dev.bat
# 或: python -m uvicorn backend.main:app --reload --port 8765

# 前端（另开终端）
cd frontend
npm install
npm run dev    # http://127.0.0.1:5173
```

## 脚本说明

| 脚本 | 用途 | 谁需要 |
|------|------|--------|
| `start.bat` | 启动软件 | 所有用户 |
| `build.bat` | 构建前端 | 仅开发/打包时 |
| `pack.bat` | 生成可分发文件夹 | 复制到其他电脑前 |
| `dev.bat` | 开发模式（仅后端热重载） | 开发者 |

## 文档

- 产品需求：[docs/PRD.md](docs/PRD.md)
- 导入格式：[docs/PRD/05-import-format.md](docs/PRD/05-import-format.md)
- **Spec Kit 开发流程**：[docs/speckit.md](docs/speckit.md)（AI 按规格驱动开发）

## Spec-Driven Development

本项目已配置 [GitHub Spec Kit](https://github.com/github/spec-kit)。在 Cursor Agent 中使用：

| 命令 | 用途 |
|------|------|
| `/speckit-constitution` | 查看/更新项目原则 |
| `/speckit-specify` | 新功能写 spec |
| `/speckit-clarify` | 澄清需求（plan 前） |
| `/speckit-plan` | 技术方案 |
| `/speckit-tasks` | 任务分解 |
| `/speckit-implement` | 按任务实现 |

棕地基线规格：`specs/000-local-quiz-app/`。详见 [docs/speckit.md](docs/speckit.md)。

## 技术栈

FastAPI + SQLite + Vue 3 + Element Plus + ECharts
