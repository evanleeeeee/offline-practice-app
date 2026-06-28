from pydantic import BaseModel


class OverviewStats(BaseModel):
    total_questions: int
    practiced_questions: int
    total_practice_count: int
    total_exam_count: int
    overall_accuracy: float
    wrong_book_count: int
    today_practice_count: int


class SubjectStats(BaseModel):
    subject_id: int
    subject_name: str
    question_count: int
    practiced_count: int
    accuracy: float


class DailyTrend(BaseModel):
    date: str
    practice_count: int
    exam_count: int
    accuracy: float


class StatisticsOut(BaseModel):
    overview: OverviewStats
    by_subject: list[SubjectStats]
    daily_trend: list[DailyTrend]
    weak_categories: list[dict]
