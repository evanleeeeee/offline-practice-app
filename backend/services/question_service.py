import json

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from backend.models.category import Category
from backend.models.question import Question, QuestionOption
from backend.models.subject import Subject
from backend.models.tag import QuestionTag, Tag
from backend.schemas.question import (
    OptionSchema,
    QuestionCreate,
    QuestionOut,
    QuestionUpdate,
)


def _attach_tags(db: Session, question: Question, tag_names: list[str]):
    db.query(QuestionTag).filter(QuestionTag.question_id == question.id).delete()
    for name in tag_names:
        name = name.strip()
        if not name:
            continue
        tag = db.scalar(select(Tag).where(Tag.name == name))
        if not tag:
            tag = Tag(name=name)
            db.add(tag)
            db.flush()
        db.add(QuestionTag(question_id=question.id, tag_id=tag.id))


def _set_options(db: Session, question: Question, options: list[OptionSchema]):
    db.query(QuestionOption).filter(QuestionOption.question_id == question.id).delete()
    for idx, opt in enumerate(options):
        db.add(
            QuestionOption(
                question_id=question.id,
                label=opt.label,
                content=opt.content,
                sort_order=opt.sort_order or idx,
                is_correct=opt.is_correct,
            )
        )


def _derive_answer_from_options(qtype: str, options: list[OptionSchema]) -> str:
    labels = [o.label.upper() for o in options if o.is_correct]
    if qtype == "single":
        return labels[0] if labels else ""
    if qtype == "multiple":
        return ",".join(sorted(labels))
    return ""


def _validate_choice_options(qtype: str, options: list[OptionSchema]):
    if qtype not in ("single", "multiple"):
        return
    correct = [o for o in options if o.is_correct]
    if qtype == "single" and len(correct) != 1:
        raise ValueError("单选题必须有且仅有一个正确答案")
    if qtype == "multiple" and len(correct) < 1:
        raise ValueError("多选题至少需要一个正确答案")


VALID_QUESTION_TYPES = frozenset({"single", "multiple", "judge", "fill", "short", "calc", "code"})


def _collect_fill_blank_ids_from_stem(stem: str) -> set[str]:
    try:
        doc = json.loads(stem)
    except (json.JSONDecodeError, TypeError):
        return set()
    if doc.get("type") != "doc":
        return set()

    ids: set[str] = set()

    def walk(node):
        if not isinstance(node, dict):
            return
        if node.get("type") == "fillBlank":
            blank_id = (node.get("attrs") or {}).get("id")
            if blank_id:
                ids.add(blank_id)
        for child in node.get("content") or []:
            walk(child)

    walk(doc)
    return ids


def _validate_category(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if not category:
        raise ValueError("章节不存在，请先在「科目章节」中配置")
    return category


def _validate_question_type(qtype: str):
    if qtype not in VALID_QUESTION_TYPES:
        raise ValueError("题型不合法")


def _validate_fill_answer(answer: str, stem: str | None = None):
    try:
        data = json.loads(answer)
    except json.JSONDecodeError as exc:
        raise ValueError("填空题答案格式无效") from exc
    if data.get("type") != "fill":
        raise ValueError("填空题答案格式无效")
    blanks = data.get("blanks") or []
    if not blanks:
        raise ValueError("填空题至少需要一个填空位")
    answer_ids = set()
    for blank in blanks:
        blank_id = blank.get("id")
        if blank_id:
            answer_ids.add(blank_id)
        if not str(blank.get("answer") or "").strip():
            label = blank.get("label") or f"填空{blank.get('index', '')}"
            raise ValueError(f"{label}的标准答案不能为空")
    if stem:
        stem_ids = _collect_fill_blank_ids_from_stem(stem)
        if stem_ids and answer_ids != stem_ids:
            raise ValueError("填空答案与题干中的空位不一致，请重新插入填空或调整答案")


def question_to_out(question: Question) -> QuestionOut:
    category = question.category
    subject_name = category.subject.name if category and category.subject else None
    return QuestionOut(
        id=question.id,
        category_id=question.category_id,
        type=question.type,
        stem=question.stem,
        answer=question.answer,
        analysis=question.analysis,
        difficulty=question.difficulty,
        content_format=getattr(question, "content_format", "plain") or "plain",
        options=[
            OptionSchema(
                label=o.label,
                content=o.content,
                sort_order=o.sort_order,
                is_correct=bool(o.is_correct),
            )
            for o in question.options
        ],
        tags=[qt.tag.name for qt in question.tags],
        category={
            "id": category.id,
            "name": category.name,
            "subject_id": category.subject_id,
            "subject_name": subject_name,
        }
        if category
        else None,
        created_at=question.created_at,
        updated_at=question.updated_at,
    )


def create_question(db: Session, data: QuestionCreate) -> Question:
    _validate_question_type(data.type)
    _validate_category(db, data.category_id)
    options = data.options or []
    _validate_choice_options(data.type, options)
    if data.type == "fill":
        _validate_fill_answer(data.answer, data.stem)
    answer = data.answer
    if data.type in ("single", "multiple") and options:
        answer = _derive_answer_from_options(data.type, options) or answer
    question = Question(
        category_id=data.category_id,
        type=data.type,
        stem=data.stem,
        answer=answer,
        analysis=data.analysis,
        difficulty=data.difficulty,
        content_format=data.content_format,
    )
    db.add(question)
    db.flush()
    if data.options:
        _set_options(db, question, data.options)
    if data.tags:
        _attach_tags(db, question, data.tags)
    db.commit()
    db.refresh(question)
    return get_question(db, question.id)


def update_question(db: Session, question_id: int, data: QuestionUpdate) -> Question | None:
    question = get_question(db, question_id)
    if not question:
        return None
    qtype = data.type or question.type
    if data.type is not None:
        _validate_question_type(data.type)
    if data.category_id is not None:
        _validate_category(db, data.category_id)
    if data.options is not None:
        _validate_choice_options(qtype, data.options)
    if qtype == "fill" and data.answer is not None:
        stem = data.stem if data.stem is not None else question.stem
        _validate_fill_answer(data.answer, stem)
    for field in ("category_id", "type", "stem", "answer", "analysis", "difficulty", "content_format"):
        value = getattr(data, field)
        if value is not None:
            setattr(question, field, value)
    if data.options is not None:
        qtype = data.type or question.type
        if qtype in ("single", "multiple"):
            derived = _derive_answer_from_options(qtype, data.options)
            if derived:
                question.answer = derived
        _set_options(db, question, data.options)
    if data.tags is not None:
        _attach_tags(db, question, data.tags)
    db.commit()
    db.refresh(question)
    return question


def get_question(db: Session, question_id: int) -> Question | None:
    return db.scalar(
        select(Question)
        .options(
            selectinload(Question.options),
            selectinload(Question.tags).selectinload(QuestionTag.tag),
            selectinload(Question.category).selectinload(Category.subject),
        )
        .where(Question.id == question_id)
    )


def list_questions(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    subject_id: int | None = None,
    category_id: int | None = None,
    qtype: str | None = None,
    difficulty: int | None = None,
    keyword: str | None = None,
) -> tuple[list[Question], int]:
    stmt = (
        select(Question)
        .join(Category, Question.category_id == Category.id)
        .options(
            selectinload(Question.options),
            selectinload(Question.tags).selectinload(QuestionTag.tag),
            selectinload(Question.category).selectinload(Category.subject),
        )
    )
    if subject_id:
        stmt = stmt.where(Category.subject_id == subject_id)
    if category_id:
        stmt = stmt.where(Question.category_id == category_id)
    if qtype:
        stmt = stmt.where(Question.type == qtype)
    if difficulty:
        stmt = stmt.where(Question.difficulty == difficulty)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(or_(Question.stem.like(like), Question.answer.like(like)))

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.scalar(count_stmt) or 0
    items = list(
        db.scalars(
            stmt.order_by(Question.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
    )
    return items, total


def delete_question(db: Session, question_id: int) -> bool:
    question = db.get(Question, question_id)
    if not question:
        return False
    db.delete(question)
    db.commit()
    return True


def get_or_create_subject(db: Session, name: str) -> Subject:
    subject = db.scalar(select(Subject).where(Subject.name == name))
    if subject:
        return subject
    subject = Subject(name=name)
    db.add(subject)
    db.flush()
    return subject


def get_or_create_category_path(db: Session, subject: Subject, path: str) -> Category:
    parts = [p.strip() for p in path.split("/") if p.strip()]
    if not parts:
        raise ValueError("章节路径不能为空")
    parent_id = None
    category = None
    for part in parts:
        category = db.scalar(
            select(Category).where(
                Category.subject_id == subject.id,
                Category.parent_id == parent_id,
                Category.name == part,
            )
        )
        if not category:
            category = Category(subject_id=subject.id, parent_id=parent_id, name=part)
            db.add(category)
            db.flush()
        parent_id = category.id
    return category
