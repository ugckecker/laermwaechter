from datetime import datetime
from typing import Optional
from pydantic import BaseModel, field_validator

VALID_CLASSES = {
    "auto", "poser_engine_rev", "bus", "garbage_truck",
    "street_cleaner", "humans", "music_event", "construction",
    "birds", "unknown",
}


class EventCreate(BaseModel):
    node_id: str
    start_time: datetime
    end_time: datetime
    lat: float
    lon: float
    duration_ms: int
    db_max: Optional[float] = None
    db_avg: Optional[float] = None
    predicted_class: str = "unknown"
    confidence: Optional[float] = None
    features_json: Optional[str] = None

    @field_validator("predicted_class")
    @classmethod
    def validate_class(cls, v: str) -> str:
        if v not in VALID_CLASSES:
            raise ValueError(f"Unbekannte Klasse: {v}")
        return v

    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and not 0.0 <= v <= 1.0:
            raise ValueError("confidence muss zwischen 0 und 1 liegen")
        return v


class EventLabel(BaseModel):
    human_label: str
    review_status: str = "reviewed"

    @field_validator("human_label")
    @classmethod
    def validate_label(cls, v: str) -> str:
        if v not in VALID_CLASSES:
            raise ValueError(f"Unbekannte Klasse: {v}")
        return v
