from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.services.propagation_service import PropagationService

router = APIRouter(prefix="/propagation", tags=["propagation"])


@router.get("/graph")
def get_graph(root_id: Optional[int] = None, db: Session = Depends(get_db)):
    service = PropagationService(db)
    return service.get_graph_data(root_id=root_id)


@router.get("/key-nodes")
def get_key_nodes(top_n: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)):
    service = PropagationService(db)
    return service.get_key_nodes(top_n=top_n)
