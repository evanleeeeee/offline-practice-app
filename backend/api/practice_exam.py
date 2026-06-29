from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.database import get_db
from backend.models.exam import ExamAnswer, ExamRecord
from backend.models.practice import PracticeSession
from backend.models.question import Question
from backend.schemas.exam import ExamDetailOut, ExamRecordOut, ExamStartRequest, ExamSubmitRequest
from backend.schemas.practice import (
    PracticeAnswerRequest,
    PracticeResultOut,
    PracticeSessionOut,
    PracticeStartRequest,
)
from backend.services.exam_engine import (
    check_answer,
    start_exam,
    start_practice_session,
    submit_exam,
    submit_practice_answer,
)
from backend.services.question_service import get_question, question_to_out

router = APIRouter(tags=["practice-exam"])


@router.post("/api/practice/start")
def practice_start(data: PracticeStartRequest, db: Session = Depends(get_db)):
    session, questions = start_practice_session(
        db, data.subject_id, data.category_id, data.type, data.difficulty, data.count
    )
    full_questions = []
    for q in questions:
        fq = get_question(db, q.id)
        if fq:
            full_questions.append(fq)
    return {
        "session": PracticeSessionOut(
            id=session.id,
            mode=session.mode,
            filters=session.filters,
            total_count=session.total_count,
            correct_count=session.correct_count,
            question_ids=[q.id for q in full_questions],
        ),
        "questions": [question_to_out(q) for q in full_questions],
    }


@router.post("/api/practice/{session_id}/answer", response_model=PracticeResultOut)
def practice_answer(session_id: int, data: PracticeAnswerRequest, db: Session = Depends(get_db)):
    try:
        graded, question = submit_practice_answer(db, session_id, data.question_id, data.user_answer)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    session = db.get(PracticeSession, session_id)
    return PracticeResultOut(
        is_correct=graded.is_correct,
        correct_answer=question.answer,
        analysis=question.analysis,
        graded_by=graded.graded_by,
        ai_feedback=graded.ai_feedback,
        ai_score=graded.ai_score,
        session=PracticeSessionOut(
            id=session.id,
            mode=session.mode,
            filters=session.filters,
            total_count=session.total_count,
            correct_count=session.correct_count,
            question_ids=[],
        ),
    )


@router.post("/api/exams/start")
def exam_start(data: ExamStartRequest, db: Session = Depends(get_db)):
    try:
        record, questions = start_exam(
            db,
            data.title,
            data.question_ids,
            data.random_rules,
            data.duration_minutes,
            data.allow_review,
        )
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    full_questions = []
    for q in questions:
        fq = get_question(db, q.id)
        if fq:
            full_questions.append(fq)
    return {
        "record": ExamRecordOut.model_validate(record),
        "questions": [question_to_out(q) for q in full_questions],
    }


@router.get("/api/exams/{record_id}")
def get_exam(record_id: int, db: Session = Depends(get_db)):
    record = db.get(ExamRecord, record_id)
    if not record:
        raise HTTPException(404, "考试不存在")
    answers = list(
        db.scalars(
            select(ExamAnswer)
            .options(selectinload(ExamAnswer.question).selectinload(Question.options))
            .where(ExamAnswer.record_id == record_id)
            .order_by(ExamAnswer.sort_order)
        ).all()
    )
    return {
        "record": ExamRecordOut.model_validate(record),
        "answers": [
            {
                "question_id": a.question_id,
                "user_answer": a.user_answer,
                "is_correct": a.is_correct,
                "is_marked": a.is_marked,
                "question": question_to_out(a.question) if a.question else None,
            }
            for a in answers
        ],
    }


@router.post("/api/exams/{record_id}/submit")
def exam_submit(record_id: int, data: ExamSubmitRequest, db: Session = Depends(get_db)):
    try:
        record = submit_exam(
            db,
            record_id,
            [a.model_dump() for a in data.answers],
        )
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    return ExamRecordOut.model_validate(record)


@router.get("/api/exams", response_model=list[ExamRecordOut])
def list_exams(db: Session = Depends(get_db)):
    records = db.scalars(select(ExamRecord).order_by(ExamRecord.id.desc()).limit(50)).all()
    return [ExamRecordOut.model_validate(r) for r in records]
