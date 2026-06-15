from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db.database import get_session
from app.db.models import Measurement, Node
from app.schemas.measurement import MeasurementCreate

router = APIRouter(prefix="/measurements", tags=["measurements"])


@router.post("", status_code=201)
def create_measurement(payload: MeasurementCreate, session: Session = Depends(get_session)):
    node = session.exec(select(Node).where(Node.node_id == payload.node_id)).first()
    if not node:
        raise HTTPException(status_code=404, detail=f"Node '{payload.node_id}' nicht gefunden")
    measurement = Measurement(**payload.model_dump())
    session.add(measurement)
    session.commit()
    session.refresh(measurement)
    return {"id": measurement.id, "node_id": measurement.node_id}


@router.get("/recent")
def get_recent(limit: int = 50, session: Session = Depends(get_session)):
    results = session.exec(
        select(Measurement).order_by(Measurement.timestamp.desc()).limit(limit)
    ).all()
    return results
