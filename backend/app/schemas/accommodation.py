from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field, model_validator

from .common import AvailabilityStatus, SourceMetadata


class AccommodationType(str, Enum):
    HOTEL = "HOTEL"
    RESORT = "RESORT"
    HOMESTAY = "HOMESTAY"
    GUESTHOUSE = "GUESTHOUSE"
    VILLA = "VILLA"


class AccommodationOption(BaseModel):
    property_name: str
    accommodation_type: AccommodationType

    location: str
    description: str | None = None

    room_type: str | None = None

    price_per_night: Decimal | None = Field(default=None, ge=0)
    total_price: Decimal | None = Field(default=None, ge=0)

    currency: str = "INR"

    availability: AvailabilityStatus = AvailabilityStatus.UNKNOWN

    source_metadata: SourceMetadata


class AccommodationOutput(BaseModel):
    destination: str

    check_in_date: date
    check_out_date: date

    properties: list[AccommodationOption] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.check_out_date <= self.check_in_date:
            raise ValueError("Check-out must be after check-in")

        return self