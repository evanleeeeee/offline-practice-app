from pydantic import BaseModel, Field


class AiSettingsOut(BaseModel):
    ai_grading_enabled: bool = False
    ai_api_base_url: str = "https://api.openai.com/v1"
    ai_api_key_masked: str = ""
    ai_model: str = "gpt-4o-mini"
    ai_configured: bool = False


class AiSettingsUpdate(BaseModel):
    ai_grading_enabled: bool | None = None
    ai_api_base_url: str | None = None
    ai_api_key: str | None = None
    ai_model: str | None = None


class AiTestResult(BaseModel):
    ok: bool
    message: str = ""


class AiGradingMeta(BaseModel):
    graded_by: str | None = None
    ai_feedback: str | None = None
    ai_score: int | None = Field(default=None, ge=0, le=100)
