from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlmodel import Session, select
from app.db.database import get_session
from app.db.models import Measurement, Node

router = APIRouter(prefix="/api", tags=["noise"])


class NoisePayload(BaseModel):
    sensor_id: str
    latitude: float
    longitude: float
    estimated_db: float
    transport: str = "wifi"


@router.post("/noise_data", status_code=200)
def receive_noise(payload: NoisePayload, session: Session = Depends(get_session)):
    node = session.exec(select(Node).where(Node.node_id == payload.sensor_id)).first()
    if not node:
        node = Node(
            node_id=payload.sensor_id,
            name=payload.sensor_id,
            lat=payload.latitude,
            lon=payload.longitude,
        )
        session.add(node)
        session.commit()
        session.refresh(node)

    node.last_seen_at = datetime.now(timezone.utc)
    if payload.latitude != 0.0:
        node.lat = payload.latitude
        node.lon = payload.longitude
    session.add(node)

    m = Measurement(
        node_id=payload.sensor_id,
        timestamp=datetime.now(timezone.utc),
        lat=payload.latitude,
        lon=payload.longitude,
        db_a=payload.estimated_db,
    )
    session.add(m)
    session.commit()

    return {"status": "ok", "node_id": payload.sensor_id, "db": payload.estimated_db}
