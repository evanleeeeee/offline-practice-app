# 06 — 页面与交互

## 路由表

| 路径 | 页面 | 说明 |
|------|------|------|
| `/` | Dashboard | 首页总览、快捷入口 |
| `/taxonomy` | 科目章节 | 科目 + 树形章节 CRUD（001 新增） |
| `/subjects` | 科目管理 | 科目 CRUD（遗留，侧栏以 /taxonomy 为主） |
| `/questions` | 题库列表 | 题目分页筛选 |
| `/questions/new` | 新增题目 | 手动录入 |
| `/questions/:id/edit` | 编辑题目 | |
| `/import` | 导入题库 | Excel 上传预览 |
| `/practice` | 自由刷题配置 | 选择范围与题数 |
| `/practice/:sessionId` | 刷题进行中 | 即时解析 |
| `/exams` | 考试列表 | 试卷模板 |
| `/exams/new` | 新建试卷 | 固定/随机 |
| `/exams/:recordId/take` | 考试答题 | 倒计时+答题卡 |
| `/exams/:recordId/result` | 考试结果 | 分数+错题 |
| `/wrong-book` | 错题本 | 筛选+重做 |
| `/statistics` | 数据统计 | 图表 |
| `/settings` | 设置 | 备份恢复、错题阈值（P1） |

## 布局

- 左侧固定导航栏（可折叠）
- 顶部面包屑
- 主内容区

## 关键交互

### 科目章节（/taxonomy）
- 左侧：科目列表，支持新增/重命名/删除（有题不可删）
- 右侧：el-tree 章节树，支持多级嵌套增删改
- 删除有题目的章节/科目时后端拦截并提示

### 新增/编辑题目（QuestionForm）
- **科目** el-select + **章节** el-tree-select（层级路径展示）
- **题型**：单选 / 多选 / 判断 / 填空 / 问答
- **题干 / 解析 / 选项 / 问答参考答案**：TipTap 富文本（图片上传、代码块、LaTeX 公式）
- **单选/多选**：每行选项带「正确」checkbox；单选互斥
- **判断**：对/错 radio
- **填空**：题干「插入填空」→ 内联「填空n」标签；答案区同步子字段；保存 structured JSON
- **问答**：录入参考答案；刷题提交后展示参考，不自动判分
- 科目下无章节时禁用保存并引导至 /taxonomy

### 刷题/考试答题页
- 左侧或下方：答题卡网格，颜色区分 已答/未答/标记
- 题干区：题型标签 + 难度 + 科目章节
- 选项区：点击或键盘 1-4 选择
- 底部：上一题 / 下一题 / 标记 / 交卷
- 刷题模式：提交当前题后展开解析区
- 考试模式：交卷前不显示解析（除非设置允许）

### 导入页
- 步骤条：上传 → 预览 → 确认
- 预览表格：错误行红色背景 + 错误原因列
- 摘要：总行数、有效行、无效行、将新建科目/章节数

## 组件清单

| 组件 | 用途 |
|------|------|
| QuestionRenderer | 渲染题干+选项（富文本/多空填空） |
| QuestionForm | 题目录入表单（TipTap + 选项勾选 + 填空联动） |
| RichTextEditor | TipTap 编辑封装 |
| RichTextViewer | TipTap 只读渲染 |
| FillAnswerFields | 填空答案子字段列表 |
| AnswerSheet | 答题卡 |
| CategoryTree | 章节树选择 |
| ImportPreview | 导入预览表格 |
| StatChart | ECharts 封装 |
