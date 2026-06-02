from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import TextEntry, TopicCluster, Alert
from app.schemas import DashboardOverview, SentimentDistribution, KeywordItem, TrendPoint, AlertResponse, PropagationGraph
from app.services.topic_service import TopicClusteringService
from app.services.trend_service import TrendService
from app.services.propagation_service import PropagationService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    positive = db.query(TextEntry).filter(TextEntry.sentiment_label == "positive").count()
    neutral = db.query(TextEntry).filter(TextEntry.sentiment_label == "neutral").count()
    negative = db.query(TextEntry).filter(TextEntry.sentiment_label == "negative").count()

    clusters = db.query(TopicCluster).order_by(TopicCluster.text_count.desc()).limit(10).all()
    topic_ranking = [
        {"id": c.id, "label": c.label, "count": c.text_count, "keywords": c.keywords}
        for c in clusters
    ]

    trend_service = TrendService(db)
    sentiment_trend = trend_service.get_sentiment_trend(window="day")

    topic_service = TopicClusteringService(db)
    keywords_raw = topic_service.get_global_keywords(top_n=100)
    keywords = [{"name": k, "value": round(v, 4)} for k, v in keywords_raw]

    alerts = db.query(Alert).order_by(Alert.triggered_at.desc()).limit(20).all()
    alerts_data = [
        {
            "id": a.id,
            "alert_type": a.alert_type,
            "description": a.description,
            "severity": a.severity,
            "triggered_at": a.triggered_at.isoformat() if a.triggered_at else "",
            "is_read": a.is_read,
        }
        for a in alerts
    ]

    prop_service = PropagationService(db)
    propagation_graph = prop_service.get_graph_data()

    return {
        "sentiment_distribution": {
            "positive": positive,
            "neutral": neutral,
            "negative": negative,
        },
        "topic_ranking": topic_ranking,
        "sentiment_trend": sentiment_trend,
        "keywords": keywords,
        "alerts": alerts_data,
        "propagation_graph": propagation_graph,
    }
