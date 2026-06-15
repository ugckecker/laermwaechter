from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db.database import get_session
from app.db.models import Node
from app.schemas.node import NodeRegister

router = APIRouter(prefix="/nodes", tags=["nodes"])


@router.post("/register", status_code=201)
def register_node(payload: NodeRegister, session: Session = Depends(get_session)):
    existing = session.exec(select(Node).where(Node.node_id == payload.node_id)).first()
    if existing:
        existing.name = payload.name
        existing.lat = payload.lat
        existing.lon = payload.lon
        existing.location_label = payload.location_label
        existing.last_seen_at = datetime.now(timezone.utc)
        session.add(existing)
        session.commit()
        session.refresh(existing)
        return {"action": "updated", "node_id": existing.node_id}
    node = Node(**payload.model_dump())
    session.add(node)
    session.commit()
    session.refresh(node)
    return {"action": "created", "node_id": node.node_id}
