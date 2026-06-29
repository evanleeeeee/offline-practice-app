import json
import random
import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.config import WRONG_BOOK_REMOVE_THRESHOLD
from backend.models.category import Category
from backend.models.exam import ExamAnswer, ExamRecord
from backend.models.practice import PracticeAnswer, PracticeSession
from backend.models.question import Question
from backend.models.wrong_book import WrongQuestion
from backend.services.ai_grading_service import grade_with_ai
from backend.services.constants import normalize_judge_answer
from backend.services.settings_service import get_or_create_settings


@dataclass
class GradingResult:
    is_correct: bool | None
    graded_by: str
    ai_feedback: str | None = None
    ai_score: int | None = None


def _correct_labels_from_options(question: Question) -> list[str]:
    return [o.label.strip().upper() for o in question.options if o.is_correct]


def _resolve_choice_answer(question: Question) -> str:
    labels = _correct_labels_from_options(question)
    if not labels:
        return question.answer.strip()
    if question.type == "multiple":
        return ",".join(sorted(labels))
    return labels[0]


def _check_fill_answer(correct_raw: str, user_raw: str) -> bool:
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


def grade_answer(
    db: Session, question: Question, user_answer: str | None, *, use_ai: bool = True
) -> GradingResult:
    rule_result = check_answer(question, user_answer)

    if question.type not in ("fill", "short"):
        return GradingResult(is_correct=rule_result, graded_by="rule")

    if not use_ai:
        if question.type == "short":
            return GradingResult(is_correct=None, graded_by="manual")
        return GradingResult(is_correct=rule_result, graded_by="rule")

    settings = get_or_create_settings(db)
    if not settings.ai_grading_enabled:
        if question.type == "short":
            return GradingResult(is_correct=None, graded_by="manual")
        return GradingResult(is_correct=rule_result, graded_by="rule")

    if question.type == "fill" and rule_result is True:
        return GradingResult(is_correct=True, graded_by="rule")

    if not (settings.ai_api_key or "").strip():
        if question.type == "short":
            return GradingResult(is_correct=None, graded_by="manual", ai_feedback="未配置 API Key，请对照参考答案")
        return GradingResult(is_correct=rule_result, graded_by="rule")

    try:
        ai = grade_with_ai(question, user_answer or "", settings)
        return GradingResult(
            is_correct=ai.is_correct,
            graded_by="ai",
            ai_feedback=ai.feedback,
            ai_score=ai.score,
        )
    except ValueError as exc:
        if question.type == "short":
            return GradingResult(is_correct=None, graded_by="manual", ai_feedback=str(exc))
        return GradingResult(
            is_correct=rule_result,
            graded_by="rule",
            ai_feedback=f"AI 阅卷失败，已使用规则判分：{exc}",
        )


PRACTICE_QUESTION_TYPES = ("single", "multiple", "judge")


def pick_random_questions(
    db: Session,
    count: int,
    subject_id: int | None = None,
    category_id: int | None = None,
    qtype: str | None = None,
    difficulty: int | None = None,
    question_ids: list[int] | None = None,
    types: tuple[str, ...] | list[str] | None = None,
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
        if types:
            stmt = stmt.where(Question.type.in_(types))
        elif qtype:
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
        db,
        count,
        subject_id,
        category_id,
        difficulty=difficulty,
        types=PRACTICE_QUESTION_TYPES,
    )
    session = PracticeSession(
        mode="free",
        filters={
            "subject_id": subject_id,
            "category_id": category_id,
            "types": list(PRACTICE_QUESTION_TYPES),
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
) -> tuple[GradingResult, Question]:
    session = db.get(PracticeSession, session_id)
    question = db.scalar(
        select(Question).options(selectinload(Question.options)).where(Question.id == question_id)
    )
    if not session or not question:
        raise ValueError("会话或题目不存在")

    is_correct = grade_answer(db, question, user_answer)
    db.add(
        PracticeAnswer(
            session_id=session_id,
            question_id=question_id,
            user_answer=user_answer,
            is_correct=is_correct.is_correct,
        )
    )
    if is_correct.is_correct:
        session.correct_count += 1
    if is_correct.is_correct is not None:
        record_wrong(db, question_id, is_correct.is_correct)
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
            graded = grade_answer(db, question, user_answer, use_ai=False)
            ea.is_correct = graded.is_correct
            if graded.is_correct:
                correct += 1
            if graded.is_correct is not None:
                record_wrong(db, ea.question_id, bool(graded.is_correct))

    record.correct_count = correct
    record.score = round(correct / record.total_count * 100, 1) if record.total_count else 0
    record.finished_at = __import__("datetime").datetime.now()
    db.commit()
    db.refresh(record)
    return record
