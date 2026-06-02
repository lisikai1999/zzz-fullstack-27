from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import TopicCluster
from app.schemas import TopicClusterResponse, KeywordItem
from app.services.topic_service import TopicClusteringService

router = APIRouter(prefix="/topics", tags=["topics"])


@router.post("/cluster")
def run_clustering(
    n_clusters: int = Query(8, ge=2, le=20),
    db: Session = Depends(get_db),
):
    service = TopicClusteringService(db)
    clusters = service.run_clustering(n_clusters=n_clusters)
    return {"clusters": clusters}


@router.get("/", response_model=list[TopicClusterResponse])
def list_clusters(db: Session = Depends(get_db)):
    return db.query(TopicCluster).order_by(TopicCluster.text_count.desc()).all()


@router.get("/keywords")
def get_keywords(top_n: int = Query(100, ge=10, le=500), db: Session = Depends(get_db)):
    service = TopicClusteringService(db)
    keywords = service.get_global_keywords(top_n=top_n)
    return [KeywordItem(name=k, value=round(v, 4)) for k, v in keywords]
