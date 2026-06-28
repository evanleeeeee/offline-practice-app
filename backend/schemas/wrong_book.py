from datetime import datetime

from pydantic import BaseModel


class WrongQuestionOut(BaseModel):
    id: int
    question_id: int
    wrong_count: int
    consecutive_correct: int
    mastered: bool
    last_wrong_at: datetime
    question: dict | None = None

    model_config = {"from_attributes": True}


class WrongBookListOut(BaseModel):
    items: list[WrongQuestionOut]
    total: int
