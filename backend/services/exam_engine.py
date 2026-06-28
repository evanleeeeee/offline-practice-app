import json
import random
import re

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.config import WRONG_BOOK_REMOVE_THRESHOLD
from backend.models.category import Category
from backend.models.exam import ExamAnswer, ExamRecord
from backend.models.practice import PracticeAnswer, PracticeSession
from backend.models.question import Question
from backend.models.wrong_book import WrongQuestion
from backend.services.constants import normalize_judge_answer


def _correct_labels_from_options(question: Question) -> list[str]:
    return [o.label.strip().upper() for o in question.options if o.is_correct]


def _resolve_choice_answer(question: Question) -> str:
    labels = _correct_labels_from_options(question)
    if not labels:
        return question.answer.strip()
    if question.type == "multiple":
        return ",".join(sorted(labels))
    return labels[0]


def _resolve_choice_answer(question: Question) -> str:
    user_raw = user_raw.strip()
    try:
        correct_data = json.loads(correct_raw)
    except json.JSONDecodeError:
        return user_raw.lower() == correct_raw.strip().lower()

    if correct_data.get("type") != "fill":
        return user_raw.lower() == correct_raw.strip().lower()

    blanks = correct_data.get("blanks") or []
    correct_by_id = {
        b["id"]: str(b.get("answer") or "").strip().lower()
        for b in blanks
        if b.get("id")
    }
    if not correct_by_id:
        return False

    try:
        user_data = json.loads(user_raw)
    except json.JSONDecodeError:
        if len(correct_by_id) == 1:
            only = next(iter(correct_by_id.values()))
            return user_raw.lower() == only
        return False

    if not isinstance(user_data, dict):
        return False

    for blank_id, expected in correct_by_id.items():
        actual = str(user_data.get(blank_id, "")).strip().lower()
        if actual != expected:
            return False
    return True


def check_answer(question: Question, user_answer: str | None) -> bool | None:
    if user_answer is None:
        return False
    if question.type == "short":
        return None
    user = user_answer.strip()

    if question.type == "judge":
        correct = question.answer.strip()
        u = normalize_judge_answer(user) or user
        c = normalize_judge_answer(correct) or correct
        return u == c

    if question.type in ("single", "multiple"):
        correct = _resolve_choice_answer(question)
        if question.type == "multiple":
            user_set = {p.strip().upper() for p in re.split(r"[,，]", user) if p.strip()}
            correct_set = {p.strip().upper() for p in re.split(r"[,，]", correct) if p.strip()}
            return user_set == correct_set and len(correct_set) > 0
        return user.upper() == correct.upper()

    if question.type == "fill":
        return _check_fill_answer(question.answer, user)

    return user.upper() == question.answer.strip().upper()


def pick_random_questions(
    db: Session,
    count: int,
    subject_id: int | None = None,
    category_id: int | None = None,
    qtype: str | None = None,
    difficulty: int | None = None,
    question_ids: list[int] | None = None,
) -> list[Question]:
    stmt = select(Question)
    if question_ids:
        stmt = stmt.where(Question.id.in_(question_ids))
    else:
        if category_id:
            stmt = stmt.where(Question.category_id == category_id)
        elif subject_id:
            cat_ids = select(Category.id).where(Category.subject_id == subject_id)
            stmt = stmt.where(Question.category_id.in_(cat_ids))
        if qtype:
            stmt = stmt.where(Question.type == qtype)
        if difficulty:
            stmt = stmt.where(Question.difficulty == difficulty)

    all_q = list(db.scalars(stmt).all())
    if len(all_q) <= count:
        random.shuffle(all_q)
        return all_q
    return random.sample(all_q, count)


def record_wrong(db: Session, question_id: int, is_correct: bool):
    wrong = db.scalar(select(WrongQuestion).where(WrongQuestion.question_id == question_id))
    if is_correct:
        if wrong and not wrong.mastered:
            wrong.consecutive_correct += 1
            if wrong.consecutive_correct >= WRONG_BOOK_REMOVE_THRESHOLD:
                db.delete(wrong)
            else:
                wrong.updated_at = __import__("datetime").datetime.now()
        return

    if wrong:
        wrong.wrong_count += 1
        wrong.consecutive_correct = 0
        wrong.mastered = False
        wrong.last_wrong_at = __import__("datetime").datetime.now()
    else:
        db.add(WrongQuestion(question_id=question_id))


def start_practice_session(
    db: Session,
    subject_id: int | None,
    category_id: int | None,
    qtype: str | None,
    difficulty: int | None,
    count: int,
) -> tuple[PracticeSession, list[Question]]:
    questions = pick_random_questions(
        db, count, subject_id, category_id, qtype, difficulty
    )
    session = PracticeSession(
        mode="free",
        filters={
            "subject_id": subject_id,
            "category_id": category_id,
            "type": qtype,
            "difficulty": difficulty,
            "count": count,
        },
        total_count=len(questions),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session, questions


def submit_practice_answer(
    db: Session, session_id: int, question_id: int, user_answer: str
) -> tuple[bool | None, Question]:
    session = db.get(PracticeSession, session_id)
    question = db.scalar(
        select(Question).options(selectinload(Question.options)).where(Question.id == question_id)
    )
    if not session or not question:
        raise ValueError("会话或题目不存在")

    is_correct = check_answer(question, user_answer)
    db.add(
        PracticeAnswer(
            session_id=session_id,
            question_id=question_id,
            user_answer=user_answer,
            is_correct=is_correct,
        )
    )
    if is_correct:
        session.correct_count += 1
    if is_correct is not None:
        record_wrong(db, question_id, is_correct)
    db.commit()
    db.refresh(session)
    return is_correct, question


def start_exam(
    db: Session,
    title: str,
    question_ids: list[int] | None,
    random_rules: dict | None,
    duration_minutes: int,
    allow_review: bool,
) -> tuple[ExamRecord, list[Question]]:
    if question_ids:
        questions = pick_random_questions(db, len(question_ids), question_ids=question_ids)
    elif random_rules:
        questions = pick_random_questions(
            db,
            random_rules.get("count", 20),
            subject_id=random_rules.get("subject_id"),
            category_id=random_rules.get("category_id"),
            qtype=random_rules.get("type"),
            difficulty=random_rules.get("difficulty"),
        )
    else:
        raise ValueError("必须指定题目或随机规则")

    record = ExamRecord(
        title=title,
        total_count=len(questions),
        settings={"duration_minutes": duration_minutes, "allow_review": allow_review},
    )
    db.add(record)
    db.flush()
    for idx, q in enumerate(questions):
        db.add(ExamAnswer(record_id=record.id, question_id=q.id, sort_order=idx))
    db.commit()
    db.refresh(record)
    return record, questions


def submit_exam(db: Session, record_id: int, answers: list[dict]) -> ExamRecord:
    record = db.get(ExamRecord, record_id)
    if not record or record.finished_at:
        raise ValueError("考试不存在或已交卷")

    answer_map = {a["question_id"]: a for a in answers}
    exam_answers = db.scalars(
        select(ExamAnswer).where(ExamAnswer.record_id == record_id)
    ).all()
    correct = 0
    for ea in exam_answers:
        payload = answer_map.get(ea.question_id, {})
        question = db.get(Question, ea.question_id)
        user_answer = payload.get("user_answer")
        ea.user_answer = user_answer
        ea.is_marked = payload.get("is_marked", False)
        ea.time_spent_sec = payload.get("time_spent_sec")
        if question:
            is_correct = check_answer(question, user_answer)
            ea.is_correct = is_correct
            if is_correct:
                correct += 1
            if is_correct is not None:
                record_wrong(db, ea.question_id, bool(is_correct))

    record.correct_count = correct
    record.score = round(correct / record.total_count * 100, 1) if record.total_count else 0
    record.finished_at = __import__("datetime").datetime.now()
    db.commit()
    db.refresh(record)
    return record
