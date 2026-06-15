from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Node(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    node_id: str = Field(unique=True, index=True)
    name: str
    lat: float
    lon: float
    location_label: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow)
    last_seen_at: datetime = Field(default_factory=utcnow)
    status: str = Field(default="active")


class Measurement(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    node_id: str = Field(index=True)
    timestamp: datetime
    lat: float
    lon: float
    db_a: Optional[float] = None
    db_peak: Optional[float] = None
    rms: Optional[float] = None
    pm25: Optional[float] = None
    pm10: Optional[float] = None
    co2: Optional[float] = None
    voc_index: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None


class Event(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    node_id: str = Field(index=True)
    start_time: datetime
    end_time: datetime
    lat: float
    lon: float
    duration_ms: int
    db_max: Optional[float] = None
    db_avg: Optional[float] = None
    predicted_class: str = Field(default="unknown")
    confidence: Optional[float] = None
    features_json: Optional[str] = None
    review_status: str = Field(default="pending")
    human_label: Optional[str] = None


class LabelHistory(SQLModel, table=True):
    __tablename__ = "label_history"
    id: Optional[int] = Field(default=None, primary_key=True)
    event_id: int = Field(index=True)
    changed_at: datetime = Field(default_factory=utcnow)
    old_label: Optional[str] = None
    new_label: Optional[str] = None
    old_status: Optional[str] = None
    new_status: Optional[str] = None
