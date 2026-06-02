from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import TextEntry
from app.schemas import SentimentResult, SentimentDistribution
from app.services.sentiment_service import sentiment_analyzer

router = APIRouter(prefix="/sentiment", tags=["sentiment"])


@router.post("/analyze")
def analyze_text(text: str):
    label, score = sentiment_analyzer.analyze(text)
    return SentimentResult(label=label, score=score)


@router.post("/analyze-all")
def analyze_all(db: Session = Depends(get_db)):
    entries = db.query(TextEntry).filter(TextEntry.sentiment_label.is_(None)).all()
    count = 0
    for entry in entries:
        label, score = sentiment_analyzer.analyze(entry.content)
        entry.sentiment_label = label
        entry.sentiment_score = score
        count += 1
    db.commit()
    return {"analyzed": count}


@router.get("/distribution", response_model=SentimentDistribution)
def get_distribution(db: Session = Depends(get_db)):
    positive = db.query(TextEntry).filter(TextEntry.sentiment_label == "positive").count()
    neutral = db.query(TextEntry).filter(TextEntry.sentiment_label == "neutral").count()
    negative = db.query(TextEntry).filter(TextEntry.sentiment_label == "negative").count()
    return SentimentDistribution(positive=positive, neutral=neutral, negative=negative)
