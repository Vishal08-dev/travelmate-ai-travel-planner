from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class AvailabilityStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    UNAVAILABLE = "UNAVAILABLE"
    UNKNOWN = "UNKNOWN"


class SourceMetadata(BaseModel):
    provider: str
    source_url: str | None = None
    retrieved_at: datetime