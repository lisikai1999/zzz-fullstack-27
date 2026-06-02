from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models import Alert
from app.schemas import AlertResponse
from app.services.trend_service import TrendService

router = APIRouter(prefix="/trends", tags=["trends"])


@router.get("/mention-counts")
def get_mention_counts(
    window: str = Query("day", regex="^(hour|day|week)$"),
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    db: Session = Depends(get_db),
):
    service = TrendService(db)
    return service.get_mention_counts(window=window, start=start, end=end)


@router.get("/sentiment-trend")
def get_sentiment_trend(
    window: str = Query("day", regex="^(hour|day|week)$"),
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    db: Session = Depends(get_db),
):
    service = TrendService(db)
    return service.get_sentiment_trend(window=window, start=start, end=end)


@router.get("/alerts", response_model=list[AlertResponse])
def get_alerts(db: Session = Depends(get_db)):
    return db.query(Alert).order_by(Alert.triggered_at.desc()).limit(50).all()


@router.post("/check-alerts")
def check_alerts(db: Session = Depends(get_db)):
    service = TrendService(db)
    new_alerts = service.check_alerts()
    return {"new_alerts": len(new_alerts)}
