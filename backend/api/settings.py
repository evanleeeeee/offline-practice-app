from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.settings import AiSettingsOut, AiSettingsUpdate, AiTestResult
from backend.services.ai_grading_service import test_ai_connection
from backend.services.settings_service import get_or_create_settings, settings_to_out, update_settings

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("/ai", response_model=AiSettingsOut)
def get_ai_settings(db: Session = Depends(get_db)):
    row = get_or_create_settings(db)
    return settings_to_out(row)


@router.put("/ai", response_model=AiSettingsOut)
def update_ai_settings(data: AiSettingsUpdate, db: Session = Depends(get_db)):
    if data.ai_grading_enabled and data.ai_api_key is None:
        row = get_or_create_settings(db)
        if not (row.ai_api_key or "").strip():
            raise HTTPException(422, "开启 AI 阅卷前请先配置 API Key")
    row = update_settings(db, data)
    if data.ai_grading_enabled and not (row.ai_api_key or "").strip():
        raise HTTPException(422, "开启 AI 阅卷前请先配置 API Key")
    return settings_to_out(row)


@router.post("/ai/test", response_model=AiTestResult)
def test_ai_settings(db: Session = Depends(get_db)):
    row = get_or_create_settings(db)
    try:
        message = test_ai_connection(row)
        return AiTestResult(ok=True, message=message)
    except ValueError as exc:
        return AiTestResult(ok=False, message=str(exc))
