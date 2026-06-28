from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

QuestionType = Literal["single", "multiple", "judge", "fill", "short", "calc", "code"]
ContentFormat = Literal["plain", "tiptap"]


class FillBlankItem(BaseModel):
    id: str
    index: int
    answer: str


class FillAnswer(BaseModel):
    type: Literal["fill"] = "fill"
    blanks: list[FillBlankItem]


class OptionSchema(BaseModel):
    label: str
    content: str
    sort_order: int = 0
    is_correct: bool = False


class QuestionBase(BaseModel):
    category_id: int
    type: QuestionType
    stem: str
    answer: str
    analysis: str | None = None
    difficulty: int = Field(default=2, ge=1, le=3)
    content_format: ContentFormat = "plain"
    options: list[OptionSchema] = []
    tags: list[str] = []


class QuestionCreate(QuestionBase):
    pass


class QuestionUpdate(BaseModel):
    category_id: int | None = None
    type: QuestionType | None = None
    stem: str | None = None
    answer: str | None = None
    analysis: str | None = None
    difficulty: int | None = Field(default=None, ge=1, le=3)
    content_format: ContentFormat | None = None
    options: list[OptionSchema] | None = None
    tags: list[str] | None = None


class TagOut(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class CategoryBrief(BaseModel):
    id: int
    name: str
    subject_id: int
    subject_name: str | None = None

    model_config = {"from_attributes": True}


class QuestionOut(BaseModel):
    id: int
    category_id: int
    type: str
    stem: str
    answer: str
    analysis: str | None
    difficulty: int
    content_format: str = "plain"
    options: list[OptionSchema]
    tags: list[str]
    category: CategoryBrief | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SubjectUpdate(BaseModel):
    name: str | None = None
    sort_order: int | None = None


class CategoryUpdate(BaseModel):
    name: str | None = None
    parent_id: int | None = None
    sort_order: int | None = None


class QuestionListOut(BaseModel):
    items: list[QuestionOut]
    total: int
    page: int
    page_size: int


class SubjectCreate(BaseModel):
    name: str
    sort_order: int = 0


class SubjectOut(BaseModel):
    id: int
    name: str
    sort_order: int
    question_count: int = 0

    model_config = {"from_attributes": True}


class CategoryCreate(BaseModel):
    subject_id: int
    parent_id: int | None = None
    name: str
    sort_order: int = 0


class CategoryOut(BaseModel):
    id: int
    subject_id: int
    parent_id: int | None
    name: str
    sort_order: int
    children: list["CategoryOut"] = []
    question_count: int = 0

    model_config = {"from_attributes": True}


CategoryOut.model_rebuild()
