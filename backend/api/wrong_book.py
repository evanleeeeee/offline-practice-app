from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.database import get_db
from backend.models.question import Question
from backend.models.wrong_book import WrongQuestion
from backend.schemas.wrong_book import WrongBookListOut, WrongQuestionOut
from backend.services.question_service import question_to_out

router = APIRouter(prefix="/api/wrong-book", tags=["wrong-book"])


@router.get("", response_model=WrongBookListOut)
def list_wrong_book(
    subject_id: int | None = None,
    mastered: bool | None = False,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = (
        select(WrongQuestion)
        .options(selectinload(WrongQuestion.question).selectinload(Question.options))
        .order_by(WrongQuestion.last_wrong_at.desc())
    )
    if mastered is not None:
        stmt = stmt.where(WrongQuestion.mastered == mastered)

    items = list(db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all())
    if subject_id:
        items = [
            w
            for w in items
            if w.question
            and w.question.category
            and w.question.category.subject_id == subject_id
        ]
    return WrongBookListOut(
        items=[
            WrongQuestionOut(
                id=w.id,
                question_id=w.question_id,
                wrong_count=w.wrong_count,
                consecutive_correct=w.consecutive_correct,
                mastered=w.mastered,
                last_wrong_at=w.last_wrong_at,
                question=question_to_out(w.question).model_dump() if w.question else None,
            )
            for w in items
        ],
        total=len(items),
    )


@router.post("/{wrong_id}/master")
def mark_mastered(wrong_id: int, db: Session = Depends(get_db)):
    wrong = db.get(WrongQuestion, wrong_id)
    if not wrong:
        raise HTTPException(404, "记录不存在")
    wrong.mastered = True
    db.commit()
    return {"ok": True}


@router.delete("/{wrong_id}")
def remove_wrong(wrong_id: int, db: Session = Depends(get_db)):
    wrong = db.get(WrongQuestion, wrong_id)
    if not wrong:
        raise HTTPException(404, "记录不存在")
    db.delete(wrong)
    db.commit()
    return {"ok": True}
