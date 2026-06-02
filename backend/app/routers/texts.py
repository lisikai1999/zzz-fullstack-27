from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models import TextEntry
from app.schemas import TextEntryCreate, TextEntryResponse

router = APIRouter(prefix="/texts", tags=["texts"])


@router.get("/", response_model=list[TextEntryResponse])
def list_texts(
    source: Optional[str] = None,
    sentiment: Optional[str] = None,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(TextEntry)
    if source:
        query = query.filter(TextEntry.source == source)
    if sentiment:
        query = query.filter(TextEntry.sentiment_label == sentiment)
    if start:
        query = query.filter(TextEntry.publish_time >= start)
    if end:
        query = query.filter(TextEntry.publish_time <= end)
    query = query.order_by(TextEntry.publish_time.desc())
    return query.offset((page - 1) * page_size).limit(page_size).all()


@router.post("/", response_model=TextEntryResponse)
def create_text(entry: TextEntryCreate, db: Session = Depends(get_db)):
    db_entry = TextEntry(**entry.model_dump())
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry


@router.post("/batch")
def batch_create(entries: list[TextEntryCreate], db: Session = Depends(get_db)):
    db_entries = [TextEntry(**e.model_dump()) for e in entries]
    db.add_all(db_entries)
    db.commit()
    return {"created": len(db_entries)}


@router.get("/{text_id}", response_model=TextEntryResponse)
def get_text(text_id: int, db: Session = Depends(get_db)):
    return db.query(TextEntry).filter(TextEntry.id == text_id).first()
