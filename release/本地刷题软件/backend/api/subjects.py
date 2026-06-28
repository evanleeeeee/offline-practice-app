from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from backend.database import get_db
from backend.models.category import Category
from backend.models.question import Question
from backend.models.subject import Subject
from backend.schemas.question import CategoryCreate, CategoryOut, SubjectCreate, SubjectOut
from backend.services.question_service import get_or_create_subject

router = APIRouter(prefix="/api/subjects", tags=["subjects"])


def _build_category_tree(categories: list[Category], parent_id: int | None = None) -> list[CategoryOut]:
    result = []
    for cat in sorted([c for c in categories if c.parent_id == parent_id], key=lambda x: x.sort_order):
        result.append(
            CategoryOut(
                id=cat.id,
                subject_id=cat.subject_id,
                parent_id=cat.parent_id,
                name=cat.name,
                sort_order=cat.sort_order,
                question_count=len(cat.questions) if cat.questions else 0,
                children=_build_category_tree(categories, cat.id),
            )
        )
    return result


@router.get("", response_model=list[SubjectOut])
def list_subjects(db: Session = Depends(get_db)):
    subjects = db.scalars(select(Subject).order_by(Subject.sort_order, Subject.id)).all()
    result = []
    for s in subjects:
        from backend.models.question import Question

        count = (
            db.scalar(
                select(func.count(Question.id))
                .join(Category, Question.category_id == Category.id)
                .where(Category.subject_id == s.id)
            )
            or 0
        )
        result.append(SubjectOut(id=s.id, name=s.name, sort_order=s.sort_order, question_count=count))
    return result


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


@router.delete("/{subject_id}")
def delete_subject(subject_id: int, db: Session = Depends(get_db)):
    subject = db.get(Subject, subject_id)
    if not subject:
        raise HTTPException(404, "科目不存在")
    db.delete(subject)
    db.commit()
    return {"ok": True}


@router.get("/{subject_id}/categories", response_model=list[CategoryOut])
def list_categories(subject_id: int, db: Session = Depends(get_db)):
    categories = db.scalars(
        select(Category)
        .options(joinedload(Category.questions))
        .where(Category.subject_id == subject_id)
    ).all()
    return _build_category_tree(list(categories))


@router.post("/categories", response_model=CategoryOut)
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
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
