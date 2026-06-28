import io
from typing import Any

from openpyxl import Workbook, load_workbook
from sqlalchemy.orm import Session

from backend.schemas.import_export import ImportPreviewResult, ImportRowPreview
from backend.services.constants import normalize_difficulty, normalize_judge_answer, normalize_type
from backend.services.question_service import get_or_create_category_path, get_or_create_subject

COLUMNS = [
    "科目",
    "章节",
    "题型",
    "题干",
    "选项A",
    "选项B",
    "选项C",
    "选项D",
    "选项E",
    "选项F",
    "答案",
    "解析",
    "难度",
    "标签",
]

OPTION_KEYS = ["选项A", "选项B", "选项C", "选项D", "选项E", "选项F"]


def _cell(row: dict[str, Any], key: str) -> str:
    val = row.get(key, "")
    return str(val).strip() if val is not None else ""


def validate_row(row_number: int, row: dict[str, Any]) -> ImportRowPreview:
    errors: list[str] = []
    subject = _cell(row, "科目")
    category_path = _cell(row, "章节")
    raw_type = _cell(row, "题型")
    stem = _cell(row, "题干")
    answer = _cell(row, "答案")
    analysis = _cell(row, "解析") or None
    difficulty = normalize_difficulty(row.get("难度"))
    tags_raw = _cell(row, "标签")
    tags = [t.strip() for t in tags_raw.split(",") if t.strip()]

    qtype = normalize_type(raw_type)
    options = {k.replace("选项", ""): _cell(row, k) for k in OPTION_KEYS if _cell(row, k)}

    if not subject:
        errors.append("科目不能为空")
    if not category_path:
        errors.append("章节不能为空")
    if not qtype:
        errors.append(f"题型无效: {raw_type}")
    if not stem:
        errors.append("题干不能为空")
    if not answer:
        errors.append("答案不能为空")

    if qtype in ("single", "multiple") and len(options) < 2:
        errors.append("单选/多选至少需要 2 个选项")

    if qtype == "judge":
        normalized = normalize_judge_answer(answer)
        if not normalized:
            errors.append("判断题答案必须是 对/错")
        else:
            answer = normalized

    if qtype == "multiple":
        parts = [p.strip().upper() for p in answer.replace("，", ",").split(",") if p.strip()]
        if not parts:
            errors.append("多选答案格式无效")
        answer = ",".join(parts)

    if qtype == "single":
        answer = answer.strip().upper()

    preview = ImportRowPreview(
        row_number=row_number,
        subject=subject,
        category_path=category_path,
        type=qtype or raw_type,
        stem=stem,
        options=options,
        answer=answer,
        analysis=analysis,
        difficulty=difficulty,
        tags=tags,
        valid=len(errors) == 0,
        errors=errors,
    )
    return preview


def parse_excel_bytes(content: bytes) -> ImportPreviewResult:
    wb = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return ImportPreviewResult(valid_rows=[], invalid_rows=[], summary={"total": 0})

    headers = [str(h).strip() if h else "" for h in rows[0]]
    valid_rows: list[ImportRowPreview] = []
    invalid_rows: list[ImportRowPreview] = []

    for idx, row_values in enumerate(rows[1:], start=2):
        if all(v is None or str(v).strip() == "" for v in row_values):
            continue
        row_dict = {headers[i]: row_values[i] if i < len(row_values) else "" for i in range(len(headers))}
        preview = validate_row(idx, row_dict)
        if preview.valid:
            valid_rows.append(preview)
        else:
            invalid_rows.append(preview)

    subjects = {r.subject for r in valid_rows}
    summary = {
        "total": len(valid_rows) + len(invalid_rows),
        "valid_count": len(valid_rows),
        "invalid_count": len(invalid_rows),
        "subjects": sorted(subjects),
    }
    return ImportPreviewResult(valid_rows=valid_rows, invalid_rows=invalid_rows, summary=summary)


def import_rows(db: Session, rows: list[ImportRowPreview]) -> dict:
    from backend.models.question import Question, QuestionOption
    from backend.models.subject import Subject
    from backend.models.tag import QuestionTag, Tag
    from sqlalchemy import select

    created_subjects = 0
    imported = 0
    subject_cache: dict[str, Any] = {}

    for row in rows:
        if not row.valid:
            continue
        if row.subject not in subject_cache:
            before = db.scalar(select(Subject).where(Subject.name == row.subject))
            subject = get_or_create_subject(db, row.subject)
            if not before:
                created_subjects += 1
            subject_cache[row.subject] = subject

        subject = subject_cache[row.subject]
        category = get_or_create_category_path(db, subject, row.category_path)
        imported += 1

        question = Question(
            category_id=category.id,
            type=row.type,
            stem=row.stem,
            answer=row.answer,
            analysis=row.analysis,
            difficulty=row.difficulty,
        )
        db.add(question)
        db.flush()

        if row.type in ("single", "multiple"):
            for idx, (label, content) in enumerate(row.options.items()):
                db.add(
                    QuestionOption(
                        question_id=question.id,
                        label=label,
                        content=content,
                        sort_order=idx,
                    )
                )

        for tag_name in row.tags:
            tag = db.scalar(select(Tag).where(Tag.name == tag_name))
            if not tag:
                tag = Tag(name=tag_name)
                db.add(tag)
                db.flush()
            db.add(QuestionTag(question_id=question.id, tag_id=tag.id))

    db.commit()
    return {
        "imported_count": imported,
        "created_subjects": created_subjects,
        "created_categories": 0,
    }


def build_template_workbook() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "题目导入"
    ws.append(COLUMNS)
    ws.append(
        [
            "数学",
            "代数/一元二次方程",
            "单选",
            "方程 x²-5x+6=0 的根是？",
            "x=1,2",
            "x=2,3",
            "x=1,3",
            "x=3,4",
            "",
            "",
            "A",
            "因式分解 (x-2)(x-3)=0",
            "2",
            "基础,方程",
        ]
    )
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
