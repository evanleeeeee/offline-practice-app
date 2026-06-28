from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models.category import Category
from backend.models.exam import ExamAnswer, ExamRecord
from backend.models.practice import PracticeAnswer, PracticeSession
from backend.models.question import Question
from backend.models.subject import Subject
from backend.models.wrong_book import WrongQuestion
from backend.schemas.statistics import DailyTrend, OverviewStats, StatisticsOut, SubjectStats


def get_statistics(db: Session) -> StatisticsOut:
    total_questions = db.scalar(select(func.count()).select_from(Question)) or 0
    wrong_book_count = db.scalar(
        select(func.count()).select_from(WrongQuestion).where(WrongQuestion.mastered.is_(False))
    ) or 0
    total_exam_count = db.scalar(select(func.count()).select_from(ExamRecord)) or 0

    practice_ids = set(db.scalars(select(PracticeAnswer.question_id)).all())
    exam_ids = set(db.scalars(select(ExamAnswer.question_id)).all())
    practiced_questions = len(practice_ids | exam_ids)

    practice_results = db.scalars(
        select(PracticeAnswer.is_correct).where(PracticeAnswer.is_correct.isnot(None))
    ).all()
    exam_results = db.scalars(
        select(ExamAnswer.is_correct).where(ExamAnswer.is_correct.isnot(None))
    ).all()
    combined = [x for x in practice_results if x is not None] + [x for x in exam_results if x is not None]
    overall_accuracy = round(sum(1 for x in combined if x) / len(combined) * 100, 1) if combined else 0.0

    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_practice = db.scalar(
        select(func.count())
        .select_from(PracticeAnswer)
        .join(PracticeSession, PracticeAnswer.session_id == PracticeSession.id)
        .where(PracticeSession.started_at >= today_start)
    ) or 0
    total_practice_count = db.scalar(select(func.count()).select_from(PracticeAnswer)) or 0

    overview = OverviewStats(
        total_questions=total_questions,
        practiced_questions=practiced_questions,
        total_practice_count=total_practice_count,
        total_exam_count=total_exam_count,
        overall_accuracy=overall_accuracy,
        wrong_book_count=wrong_book_count,
        today_practice_count=today_practice,
    )

    subjects = db.scalars(select(Subject).order_by(Subject.sort_order, Subject.id)).all()
    by_subject: list[SubjectStats] = []
    for s in subjects:
        q_count = (
            db.scalar(
                select(func.count(Question.id))
                .join(Category, Question.category_id == Category.id)
                .where(Category.subject_id == s.id)
            )
            or 0
        )
        by_subject.append(
            SubjectStats(
                subject_id=s.id,
                subject_name=s.name,
                question_count=q_count,
                practiced_count=0,
                accuracy=0.0,
            )
        )

    daily_trend: list[DailyTrend] = []
    for i in range(29, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = day_start + timedelta(days=1)
        pc = db.scalar(
            select(func.count())
            .select_from(PracticeAnswer)
            .join(PracticeSession, PracticeAnswer.session_id == PracticeSession.id)
            .where(PracticeSession.started_at >= day_start, PracticeSession.started_at < day_end)
        ) or 0
        ec = db.scalar(
            select(func.count())
            .select_from(ExamRecord)
            .where(ExamRecord.started_at >= day_start, ExamRecord.started_at < day_end)
        ) or 0
        daily_trend.append(
            DailyTrend(date=day.isoformat(), practice_count=pc, exam_count=ec, accuracy=0.0)
        )

    weak = db.execute(
        select(Category.name, func.count(WrongQuestion.id))
        .select_from(WrongQuestion)
        .join(Question, WrongQuestion.question_id == Question.id)
        .join(Category, Question.category_id == Category.id)
        .where(WrongQuestion.mastered.is_(False))
        .group_by(Category.id)
        .order_by(func.count(WrongQuestion.id).desc())
        .limit(10)
    ).all()

    return StatisticsOut(
        overview=overview,
        by_subject=by_subject,
        daily_trend=daily_trend,
        weak_categories=[{"name": n, "wrong_count": c} for n, c in weak],
    )
