from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.statistics import StatisticsOut
from backend.services.stats_service import get_statistics

router = APIRouter(prefix="/api/statistics", tags=["statistics"])


@router.get("", response_model=StatisticsOut)
def statistics(db: Session = Depends(get_db)):
    return get_statistics(db)
