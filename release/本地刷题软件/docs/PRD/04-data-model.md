# 04 — 数据模型

## 枚举

### QuestionType（题型）
| 值 | 说明 |
|----|------|
| single | 单选题 |
| multiple | 多选题 |
| judge | 判断题 |
| fill | 填空题 |
| short | 简答题（P2 半自动判分） |
| calc | 计算题（P2） |
| code | 代码题（P2） |

### Difficulty（难度）
| 值 | 说明 |
|----|------|
| 1 | 简单 |
| 2 | 中等 |
| 3 | 困难 |

## 核心表

### subjects（科目）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| name | VARCHAR(64) UNIQUE | 科目名称 |
| sort_order | INTEGER | 排序 |
| created_at | DATETIME | |

### categories（章节，树形）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| subject_id | INTEGER FK | 所属科目 |
| parent_id | INTEGER FK NULL | 父章节，NULL 为顶级 |
| name | VARCHAR(128) | 章节名 |
| sort_order | INTEGER | |

### questions（题目）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| category_id | INTEGER FK | 所属章节 |
| type | VARCHAR(16) | 题型枚举 |
| stem | TEXT | 题干 |
| answer | TEXT | 标准答案（多选用逗号分隔如 A,C） |
| analysis | TEXT | 解析 |
| difficulty | INTEGER | 1-3 |
| extra | JSON | 扩展：图片、公式、子题等 |
| created_at | DATETIME | |
| updated_at | DATETIME | |

### question_options（选项，单选/多选）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| question_id | INTEGER FK | |
| label | VARCHAR(4) | A/B/C/D/E/F |
| content | TEXT | 选项内容 |
| sort_order | INTEGER | |

### tags / question_tags（标签多对多）
- tags: id, name
- question_tags: question_id, tag_id

### exam_templates（试卷模板）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| name | VARCHAR(128) | 试卷名称 |
| mode | VARCHAR(16) | fixed / random |
| rules | JSON | 组卷规则或固定题目 ID 列表 |
| duration_minutes | INTEGER | 时长 |
| settings | JSON | 是否回看、是否随机选项等 |

### exam_records（考试记录）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| template_id | INTEGER FK NULL | |
| title | VARCHAR(128) | 考试标题 |
| started_at | DATETIME | |
| finished_at | DATETIME NULL | |
| score | FLOAT NULL | 得分 |
| total_count | INTEGER | 总题数 |
| correct_count | INTEGER | 正确数 |

### exam_answers（考试作答明细）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| record_id | INTEGER FK | |
| question_id | INTEGER FK | |
| user_answer | TEXT | 用户答案 |
| is_correct | BOOLEAN | |
| is_marked | BOOLEAN | 是否标记 |
| time_spent_sec | INTEGER NULL | 答题耗时（P1） |
| sort_order | INTEGER | 题目顺序 |

### wrong_questions（错题本）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | |
| question_id | INTEGER FK UNIQUE | |
| wrong_count | INTEGER | 累计错误次数 |
| consecutive_correct | INTEGER | 连续答对次数（P1） |
| mastered | BOOLEAN | 是否已掌握 |
| last_wrong_at | DATETIME | |
| updated_at | DATETIME | |

### practice_sessions / practice_answers（自由刷题）
- practice_sessions: id, mode, filters(JSON), started_at, finished_at, total_count, correct_count
- practice_answers: id, session_id, question_id, user_answer, is_correct

### P1 扩展表
- favorites: id, question_id, created_at
- question_notes: id, question_id, content, updated_at
- knowledge_points: id, subject_id, name
- question_knowledge: question_id, knowledge_point_id

## 关系图

```
subjects 1──N categories 1──N questions
questions 1──N question_options
questions N──N tags
exam_templates 1──N exam_records 1──N exam_answers
questions 1──0..1 wrong_questions
practice_sessions 1──N practice_answers
```
