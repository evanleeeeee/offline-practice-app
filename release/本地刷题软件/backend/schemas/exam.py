from datetime import datetime

from pydantic import BaseModel, Field


class ExamStartRequest(BaseModel):
    title: str
    question_ids: list[int] | None = None
    random_rules: dict | None = None
    duration_minutes: int = Field(default=60, ge=1)
    allow_review: bool = True


class ExamAnswerSubmit(BaseModel):
    question_id: int
    user_answer: str | None = None
    is_marked: bool = False
    time_spent_sec: int | None = None


class ExamSubmitRequest(BaseModel):
    answers: list[ExamAnswerSubmit]


class ExamRecordOut(BaseModel):
    id: int
    title: str
    started_at: datetime
    finished_at: datetime | None
    score: float | None
    total_count: int
    correct_count: int

    model_config = {"from_attributes": True}


class ExamDetailOut(ExamRecordOut):
    answers: list[dict]
