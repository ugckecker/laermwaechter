"""
LärmWächter — Dataset-Export (TASK-0602)
Exportiert Events, Features und Labels als CSV für ML-Training.

Endpunkte:
    GET /export/events.csv
    GET /export/features.csv
    GET /export/labels.csv
"""

import csv
import io
import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select

from app.db.database import get_session
from app.db.models import Event

router = APIRouter(prefix="/export", tags=["export"])


def _csv_response(buf: io.StringIO, filename: str) -> StreamingResponse:
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/events.csv")
def export_events(session: Session = Depends(get_session)):
    """Alle Events mit Metadaten."""
    events = session.exec(select(Event).order_by(Event.id)).all()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow([
        "id", "node_id", "start_time", "end_time", "lat", "lon",
        "duration_ms", "db_max", "db_avg",
        "predicted_class", "confidence", "review_status", "human_label",
    ])
    for e in events:
        w.writerow([
            e.id, e.node_id, e.start_time, e.end_time, e.lat, e.lon,
            e.duration_ms, e.db_max, e.db_avg,
            e.predicted_class, e.confidence, e.review_status, e.human_label,
        ])
    return _csv_response(buf, "events.csv")


@router.get("/features.csv")
def export_features(session: Session = Depends(get_session)):
    """Extrahierte Features pro Event (aus features_json)."""
    events = session.exec(
        select(Event).where(Event.features_json.isnot(None)).order_by(Event.id)
    ).all()

    # Alle Feature-Keys sammeln (union über alle Events)
    parsed: list[tuple[int, dict]] = []
    all_keys: set[str] = set()
    for e in events:
        try:
            feats = json.loads(e.features_json)
        except Exception:
            feats = {}
        parsed.append((e.id, feats))
        all_keys.update(feats.keys())

    keys = sorted(all_keys)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["event_id"] + keys)
    for event_id, feats in parsed:
        w.writerow([event_id] + [feats.get(k, "") for k in keys])

    return _csv_response(buf, "features.csv")


@router.get("/labels.csv")
def export_labels(session: Session = Depends(get_session)):
    """Nur manuell gelabelte Events (Trainingsdaten für ML)."""
    events = session.exec(
        select(Event)
        .where(Event.human_label.isnot(None))
        .order_by(Event.id)
    ).all()

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["event_id", "human_label", "review_status"])
    for e in events:
        w.writerow([e.id, e.human_label, e.review_status])

    return _csv_response(buf, "labels.csv")
