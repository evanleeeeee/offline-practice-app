from pydantic import BaseModel, Field


class PracticeStartRequest(BaseModel):
    subject_id: int | None = None
    category_id: int | None = None
    type: str | None = None
    difficulty: int | None = Field(default=None, ge=1, le=3)
    count: int = Field(default=10, ge=1, le=200)


class PracticeAnswerRequest(BaseModel):
    question_id: int
    user_answer: str


class PracticeSessionOut(BaseModel):
    id: int
    mode: str
    filters: dict | None
    total_count: int
    correct_count: int
    question_ids: list[int]

    model_config = {"from_attributes": True}


class PracticeResultOut(BaseModel):
    is_correct: bool | None
    correct_answer: str
    analysis: str | None
    graded_by: str | None = None
    ai_feedback: str | None = None
    ai_score: int | None = None
    session: PracticeSessionOut
