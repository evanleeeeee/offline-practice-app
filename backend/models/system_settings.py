from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base

SETTINGS_ROW_ID = 1


class SystemSettings(Base):
    __tablename__ = "system_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ai_grading_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    ai_api_base_url: Mapped[str] = mapped_column(String(512), nullable=False, default="https://api.openai.com/v1")
    ai_api_key: Mapped[str] = mapped_column(String(512), nullable=False, default="")
    ai_model: Mapped[str] = mapped_column(String(128), nullable=False, default="gpt-4o-mini")
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
