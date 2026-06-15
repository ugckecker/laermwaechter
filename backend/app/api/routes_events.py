from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db.database import get_session
from app.db.models import Event
from app.schemas.event import EventCreate, EventLabel

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", status_code=201)
def create_event(payload: EventCreate, session: Session = Depends(get_session)):
    event = Event(**payload.model_dump())
    session.add(event)
    session.commit()
    session.refresh(event)
    return {"id": event.id, "node_id": event.node_id}


@router.get("")
def get_events(
    from_time: Optional[datetime] = None,
    to_time: Optional[datetime] = None,
    node_id: Optional[str] = None,
    predicted_class: Optional[str] = None,
    min_db: Optional[float] = None,
    session: Session = Depends(get_session),
):
    query = select(Event)
    if from_time:
        query = query.where(Event.start_time >= from_time)
    if to_time:
        query = query.where(Event.start_time <= to_time)
    if node_id:
        query = query.where(Event.node_id == node_id)
    if predicted_class:
        query = query.where(Event.predicted_class == predicted_class)
    if min_db is not None:
        query = query.where(Event.db_max >= min_db)
    return session.exec(query.order_by(Event.start_time.desc())).all()


@router.patch("/{event_id}/label")
def label_event(event_id: int, payload: EventLabel, session: Session = Depends(get_session)):
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event nicht gefunden")
    event.human_label = payload.human_label
    event.review_status = payload.review_status
    session.add(event)
    session.commit()
    session.refresh(event)
    return {"id": event.id, "human_label": event.human_label, "review_status": event.review_status}
