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
            )
        )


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
        options=[
            OptionSchema(label=o.label, content=o.content, sort_order=o.sort_order)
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
    question = Question(
        category_id=data.category_id,
        type=data.type,
        stem=data.stem,
        answer=data.answer,
        analysis=data.analysis,
        difficulty=data.difficulty,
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
    for field in ("category_id", "type", "stem", "answer", "analysis", "difficulty"):
        value = getattr(data, field)
        if value is not None:
            setattr(question, field, value)
    if data.options is not None:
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
