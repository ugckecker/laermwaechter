from typing import Optional
from pydantic import BaseModel, field_validator


class NodeRegister(BaseModel):
    node_id: str
    name: str
    lat: float
    lon: float
    location_label: Optional[str] = None

    @field_validator("lat")
    @classmethod
    def validate_lat(cls, v: float) -> float:
        if not -90 <= v <= 90:
            raise ValueError("lat muss zwischen -90 und 90 liegen")
        return v

    @field_validator("lon")
    @classmethod
    def validate_lon(cls, v: float) -> float:
        if not -180 <= v <= 180:
            raise ValueError("lon muss zwischen -180 und 180 liegen")
        return v
