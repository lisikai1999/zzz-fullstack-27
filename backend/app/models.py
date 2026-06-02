import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database import Base


class TextEntry(Base):
    __tablename__ = "text_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content = Column(Text, nullable=False)
    source = Column(String(50), nullable=False)
    author = Column(String(100), nullable=True)
    publish_time = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    sentiment_label = Column(String(10), nullable=True)
    sentiment_score = Column(Float, nullable=True)
    cluster_id = Column(Integer, nullable=True)
    parent_id = Column(Integer, ForeignKey("text_entries.id"), nullable=True)
    propagation_type = Column(String(10), nullable=True)

    children = relationship("TextEntry", backref="parent", remote_side=[id])

    __table_args__ = (
        Index("idx_publish_time", "publish_time"),
        Index("idx_sentiment", "sentiment_label"),
        Index("idx_cluster", "cluster_id"),
        Index("idx_source", "source"),
    )


class TopicCluster(Base):
    __tablename__ = "topic_clusters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    label = Column(String(200), nullable=False)
    keywords = Column(Text, nullable=False)
    representative_texts = Column(Text, nullable=True)
    text_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    alert_type = Column(String(50), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(10), nullable=False)
    related_cluster_id = Column(Integer, ForeignKey("topic_clusters.id"), nullable=True)
    triggered_at = Column(DateTime, default=datetime.datetime.utcnow)
    is_read = Column(Integer, default=0)
