from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field


class TransportMode(str, Enum):
    CAR = "CAR"
    BUS = "BUS"
    TRAIN = "TRAIN"
    FLIGHT = "FLIGHT"


class TransportOption(BaseModel):
    mode: TransportMode

    provider: str

    departure_location: str
    arrival_location: str

    departure_time: datetime
    arrival_time: datetime

    duration_minutes: int = Field(gt=0)

    price: Decimal | None = Field(default=None, ge=0)
    currency: str = "INR"

    availability_status: str = "UNKNOWN"


class RoadRoute(BaseModel):
    origin: str
    destination: str

    distance_km: float = Field(gt=0)
    duration_minutes: float = Field(gt=0)

    is_estimate: bool = True

    provider: str = "OSRM"