import json
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db.database import get_session
from app.db.models import Event, LabelHistory
from app.schemas.event import EventCreate, EventLabel
from app.services.event_detection import extract_features
from app.services.classifier import classify

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", status_code=201)
def create_event(payload: EventCreate, session: Session = Depends(get_session)):
    data = payload.model_dump()

    # Klassifikation nachholen falls Sensor "unknown" liefert oder kein Ergebnis
    if data.get("predicted_class", "unknown") == "unknown":
        try:
            start = datetime.fromisoformat(str(data["start_time"]).replace("Z", "+00:00"))
        except Exception:
            start = None
        feats = extract_features(
            db_max=data.get("db_max", 0.0),
            db_avg=data.get("db_avg", 0.0),
            duration_ms=data.get("duration_ms", 0),
            start_time=start,
        )
        cls, conf = classify(feats)
        data["predicted_class"] = cls
        if data.get("confidence") is None:
            data["confidence"] = conf
        data["features_json"] = json.dumps(feats)

    event = Event(**data)
    session.add(event)
    session.commit()
    session.refresh(event)
    return {"id": event.id, "node_id": event.node_id, "predicted_class": event.predicted_class}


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

    history = LabelHistory(
        event_id=event_id,
        old_label=event.human_label,
        new_label=payload.human_label,
        old_status=event.review_status,
        new_status=payload.review_status,
    )
    session.add(history)

    event.human_label = payload.human_label
    event.review_status = payload.review_status
    session.add(event)
    session.commit()
    session.refresh(event)
    return {"id": event.id, "human_label": event.human_label, "review_status": event.review_status}


@router.get("/{event_id}/history")
def get_label_history(event_id: int, session: Session = Depends(get_session)):
    if not session.get(Event, event_id):
        raise HTTPException(status_code=404, detail="Event nicht gefunden")
    history = session.exec(
        select(LabelHistory)
        .where(LabelHistory.event_id == event_id)
        .order_by(LabelHistory.changed_at)
    ).all()
    return history
