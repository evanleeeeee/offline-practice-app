from sqlalchemy.orm import Session

from backend.models.system_settings import SETTINGS_ROW_ID, SystemSettings
from backend.schemas.settings import AiSettingsOut, AiSettingsUpdate

MASK_PREFIX = "****"


def _mask_api_key(api_key: str) -> str:
    if not api_key:
        return ""
    if len(api_key) <= 4:
        return MASK_PREFIX
    return f"{MASK_PREFIX}{api_key[-4:]}"


def _default_settings() -> SystemSettings:
    return SystemSettings(id=SETTINGS_ROW_ID)


def get_or_create_settings(db: Session) -> SystemSettings:
    row = db.get(SystemSettings, SETTINGS_ROW_ID)
    if row:
        return row
    row = _default_settings()
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def settings_to_out(row: SystemSettings) -> AiSettingsOut:
    return AiSettingsOut(
        ai_grading_enabled=bool(row.ai_grading_enabled),
        ai_api_base_url=row.ai_api_base_url or "https://api.openai.com/v1",
        ai_api_key_masked=_mask_api_key(row.ai_api_key or ""),
        ai_model=row.ai_model or "gpt-4o-mini",
        ai_configured=bool((row.ai_api_key or "").strip()),
    )


def update_settings(db: Session, data: AiSettingsUpdate) -> SystemSettings:
    row = get_or_create_settings(db)
    if data.ai_grading_enabled is not None:
        row.ai_grading_enabled = data.ai_grading_enabled
    if data.ai_api_base_url is not None:
        row.ai_api_base_url = data.ai_api_base_url.strip() or "https://api.openai.com/v1"
    if data.ai_model is not None:
        row.ai_model = data.ai_model.strip() or "gpt-4o-mini"
    if data.ai_api_key is not None:
        key = data.ai_api_key.strip()
        if key and not key.startswith(MASK_PREFIX):
            row.ai_api_key = key
    db.commit()
    db.refresh(row)
    return row
