from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class MeasurementCreate(BaseModel):
    node_id: str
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
