from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.question import QuestionCreate, QuestionListOut, QuestionOut, QuestionUpdate
from backend.services.question_service import (
    create_question,
    delete_question,
    get_question,
    list_questions,
    question_to_out,
    update_question,
)

router = APIRouter(prefix="/api/questions", tags=["questions"])


@router.get("", response_model=QuestionListOut)
def get_questions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    subject_id: int | None = None,
    category_id: int | None = None,
    qtype: str | None = None,
    difficulty: int | None = None,
    keyword: str | None = None,
    db: Session = Depends(get_db),
):
    items, total = list_questions(
        db, page, page_size, subject_id, category_id, qtype, difficulty, keyword
    )
    return QuestionListOut(
        items=[question_to_out(q) for q in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{question_id}", response_model=QuestionOut)
def get_question_detail(question_id: int, db: Session = Depends(get_db)):
    question = get_question(db, question_id)
    if not question:
        raise HTTPException(404, "题目不存在")
    return question_to_out(question)


@router.post("", response_model=QuestionOut)
def create_question_api(data: QuestionCreate, db: Session = Depends(get_db)):
    try:
        question = create_question(db, data)
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    return question_to_out(question)


@router.put("/{question_id}", response_model=QuestionOut)
def update_question_api(question_id: int, data: QuestionUpdate, db: Session = Depends(get_db)):
    try:
        question = update_question(db, question_id, data)
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    if not question:
        raise HTTPException(404, "题目不存在")
    return question_to_out(question)


@router.delete("/{question_id}")
def delete_question_api(question_id: int, db: Session = Depends(get_db)):
    if not delete_question(db, question_id):
        raise HTTPException(404, "题目不存在")
    return {"ok": True}
