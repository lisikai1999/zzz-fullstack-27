from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class TextEntryCreate(BaseModel):
    content: str
    source: str
    author: Optional[str] = None
    publish_time: datetime
    parent_id: Optional[int] = None
    propagation_type: Optional[str] = None


class TextEntryResponse(BaseModel):
    id: int
    content: str
    source: str
    author: Optional[str]
    publish_time: datetime
    sentiment_label: Optional[str]
    sentiment_score: Optional[float]
    cluster_id: Optional[int]
    parent_id: Optional[int]
    propagation_type: Optional[str]

    class Config:
        from_attributes = True


class SentimentResult(BaseModel):
    label: str
    score: float


class SentimentDistribution(BaseModel):
    positive: int
    neutral: int
    negative: int


class TopicClusterResponse(BaseModel):
    id: int
    label: str
    keywords: str
    text_count: int
    representative_texts: Optional[str]

    class Config:
        from_attributes = True


class KeywordItem(BaseModel):
    name: str
    value: float


class TrendPoint(BaseModel):
    time: str
    positive_avg: float
    negative_avg: float
    count: int


class AlertResponse(BaseModel):
    id: int
    alert_type: str
    description: str
    severity: str
    triggered_at: datetime
    is_read: int

    class Config:
        from_attributes = True


class PropagationNode(BaseModel):
    id: int
    name: str
    symbolSize: float
    category: int
    value: int


class PropagationEdge(BaseModel):
    source: str
    target: str


class PropagationGraph(BaseModel):
    nodes: List[PropagationNode]
    edges: List[PropagationEdge]


class DashboardOverview(BaseModel):
    sentiment_distribution: SentimentDistribution
    topic_ranking: List[dict]
    sentiment_trend: List[TrendPoint]
    keywords: List[KeywordItem]
    alerts: List[AlertResponse]
    propagation_graph: PropagationGraph
