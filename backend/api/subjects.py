from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.category import Category
from backend.models.question import Question
from backend.models.subject import Subject
from backend.schemas.question import (
    CategoryCreate,
    CategoryOut,
    CategoryUpdate,
    SubjectCreate,
    SubjectOut,
    SubjectUpdate,
)
from backend.services.seed import seed_default_subjects

router = APIRouter(prefix="/api/subjects", tags=["subjects"])


def _direct_question_counts(db: Session, category_ids: list[int]) -> dict[int, int]:
    if not category_ids:
        return {}
    rows = db.execute(
        select(Question.category_id, func.count(Question.id))
        .where(Question.category_id.in_(category_ids))
        .group_by(Question.category_id)
    ).all()
    return {cid: int(cnt) for cid, cnt in rows}


def _build_category_tree(
    categories: list[Category],
    question_counts: dict[int, int],
    parent_id: int | None = None,
) -> list[CategoryOut]:
    result = []
    for cat in sorted([c for c in categories if c.parent_id == parent_id], key=lambda x: x.sort_order):
        result.append(
            CategoryOut(
                id=cat.id,
                subject_id=cat.subject_id,
                parent_id=cat.parent_id,
                name=cat.name,
                sort_order=cat.sort_order,
                question_count=question_counts.get(cat.id, 0),
                children=_build_category_tree(categories, question_counts, cat.id),
            )
        )
    return result


def _subject_question_count(db: Session, subject_id: int) -> int:
    return (
        db.scalar(
            select(func.count(Question.id))
            .join(Category, Question.category_id == Category.id)
            .where(Category.subject_id == subject_id)
        )
        or 0
    )


def _collect_descendant_ids(categories: list[Category], root_id: int) -> set[int]:
    by_parent: dict[int | None, list[Category]] = {}
    for c in categories:
        by_parent.setdefault(c.parent_id, []).append(c)
    ids = {root_id}
    stack = [root_id]
    while stack:
        pid = stack.pop()
        for child in by_parent.get(pid, []):
            ids.add(child.id)
            stack.append(child.id)
    return ids


def _category_question_count(db: Session, subject_id: int, category_id: int) -> int:
    categories = db.scalars(select(Category).where(Category.subject_id == subject_id)).all()
    ids = _collect_descendant_ids(list(categories), category_id)
    return db.scalar(select(func.count(Question.id)).where(Question.category_id.in_(ids))) or 0


@router.get("", response_model=list[SubjectOut])
def list_subjects(db: Session = Depends(get_db)):
    subjects = db.scalars(select(Subject).order_by(Subject.sort_order, Subject.id)).all()
    return [
        SubjectOut(
            id=s.id,
            name=s.name,
            sort_order=s.sort_order,
            question_count=_subject_question_count(db, s.id),
        )
        for s in subjects
    ]


@router.post("/seed-defaults")
def seed_defaults(db: Session = Depends(get_db)):
    return seed_default_subjects(db)


@router.post("/categories", response_model=CategoryOut)
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    if not db.get(Subject, data.subject_id):
        raise HTTPException(404, "科目不存在")
    if data.parent_id is not None:
        parent = db.get(Category, data.parent_id)
        if not parent or parent.subject_id != data.subject_id:
            raise HTTPException(400, "父章节不存在或不属于该科目")
    dup = db.scalar(
        select(Category).where(
            Category.subject_id == data.subject_id,
            Category.parent_id == data.parent_id,
            Category.name == data.name,
        )
    )
    if dup:
        raise HTTPException(400, "同级章节名称已存在")
    cat = Category(
        subject_id=data.subject_id,
        parent_id=data.parent_id,
        name=data.name,
        sort_order=data.sort_order,
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return CategoryOut(
        id=cat.id,
        subject_id=cat.subject_id,
        parent_id=cat.parent_id,
        name=cat.name,
        sort_order=cat.sort_order,
        children=[],
        question_count=0,
    )


@router.put("/categories/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db)):
    cat = db.get(Category, category_id)
    if not cat:
        raise HTTPException(404, "章节不存在")
    if data.parent_id is not None and data.parent_id == category_id:
        raise HTTPException(400, "章节不能设为自己的父节点")
    if data.parent_id is not None:
        parent = db.get(Category, data.parent_id)
        if not parent or parent.subject_id != cat.subject_id:
            raise HTTPException(400, "父章节不存在或不属于该科目")
    new_name = data.name if data.name is not None else cat.name
    new_parent = data.parent_id if data.parent_id is not None else cat.parent_id
    dup = db.scalar(
        select(Category).where(
            Category.subject_id == cat.subject_id,
            Category.parent_id == new_parent,
            Category.name == new_name,
            Category.id != category_id,
        )
    )
    if dup:
        raise HTTPException(400, "同级章节名称已存在")
    if data.name is not None:
        cat.name = data.name
    if data.parent_id is not None:
        cat.parent_id = data.parent_id
    if data.sort_order is not None:
        cat.sort_order = data.sort_order
    db.commit()
    db.refresh(cat)
    return CategoryOut(
        id=cat.id,
        subject_id=cat.subject_id,
        parent_id=cat.parent_id,
        name=cat.name,
        sort_order=cat.sort_order,
        children=[],
        question_count=_category_question_count(db, cat.subject_id, cat.id),
    )


@router.delete("/categories/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    cat = db.get(Category, category_id)
    if not cat:
        raise HTTPException(404, "章节不存在")
    count = _category_question_count(db, cat.subject_id, category_id)
    if count > 0:
        raise HTTPException(400, f"该章节（含子章节）下仍有 {count} 道题目，无法删除")
    db.delete(cat)
    db.commit()
    return {"ok": True}


@router.post("", response_model=SubjectOut)
def create_subject(data: SubjectCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(Subject).where(Subject.name == data.name))
    if existing:
        raise HTTPException(400, "科目已存在")
    subject = Subject(name=data.name, sort_order=data.sort_order)
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return SubjectOut(id=subject.id, name=subject.name, sort_order=subject.sort_order, question_count=0)


@router.put("/{subject_id}", response_model=SubjectOut)
def update_subject(subject_id: int, data: SubjectUpdate, db: Session = Depends(get_db)):
    subject = db.get(Subject, subject_id)
    if not subject:
        raise HTTPException(404, "科目不存在")
    if data.name is not None and data.name != subject.name:
        dup = db.scalar(select(Subject).where(Subject.name == data.name, Subject.id != subject_id))
        if dup:
            raise HTTPException(400, "科目名已存在")
        subject.name = data.name
    if data.sort_order is not None:
        subject.sort_order = data.sort_order
    db.commit()
    db.refresh(subject)
    return SubjectOut(
        id=subject.id,
        name=subject.name,
        sort_order=subject.sort_order,
        question_count=_subject_question_count(db, subject.id),
    )


@router.delete("/{subject_id}")
def delete_subject(subject_id: int, db: Session = Depends(get_db)):
    subject = db.get(Subject, subject_id)
    if not subject:
        raise HTTPException(404, "科目不存在")
    count = _subject_question_count(db, subject_id)
    if count > 0:
        raise HTTPException(400, f"该科目下仍有 {count} 道题目，无法删除")
    total = db.scalar(select(func.count(Subject.id))) or 0
    if total <= 1:
        raise HTTPException(400, "至少保留一个科目")
    db.delete(subject)
    db.commit()
    return {"ok": True}


@router.get("/{subject_id}/categories", response_model=list[CategoryOut])
def list_categories(subject_id: int, db: Session = Depends(get_db)):
    if not db.get(Subject, subject_id):
        raise HTTPException(404, "科目不存在")
    categories = list(db.scalars(select(Category).where(Category.subject_id == subject_id)).all())
    counts = _direct_question_counts(db, [c.id for c in categories])
    return _build_category_tree(categories, counts)
