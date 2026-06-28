from pydantic import BaseModel, Field


class ImportRowPreview(BaseModel):
    row_number: int
    subject: str
    category_path: str
    type: str
    stem: str
    options: dict[str, str]
    answer: str
    analysis: str | None = None
    difficulty: int = 2
    tags: list[str] = []
    valid: bool
    errors: list[str] = []


class ImportPreviewResult(BaseModel):
    valid_rows: list[ImportRowPreview]
    invalid_rows: list[ImportRowPreview]
    summary: dict


class ImportConfirmRequest(BaseModel):
    rows: list[ImportRowPreview] = Field(description="仅导入 valid=true 的行")


class ImportConfirmResult(BaseModel):
    imported_count: int
    created_subjects: int
    created_categories: int
