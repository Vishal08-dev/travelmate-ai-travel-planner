from datetime import date
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class TransportPreference(str, Enum):
    CAR = "CAR"
    BUS = "BUS"
    TRAIN = "TRAIN"
    FLIGHT = "FLIGHT"
    NO_PREFERENCE = "NO_PREFERENCE"


class AccommodationPreference(str, Enum):
    HOTEL = "HOTEL"
    RESORT = "RESORT"
    HOMESTAY = "HOMESTAY"
    GUESTHOUSE = "GUESTHOUSE"
    VILLA = "VILLA"
    NO_PREFERENCE = "NO_PREFERENCE"


class TripRequest(BaseModel):
    origin: str
    destination: str

    start_date: date
    duration_days: int = Field(gt=0)
    travellers: int = Field(gt=0)

    max_budget: Decimal | None = Field(default=None, gt=0)
    currency: str = "INR"

    transport_preference: TransportPreference = (
        TransportPreference.NO_PREFERENCE
    )

    accommodation_preference: AccommodationPreference = (
        AccommodationPreference.NO_PREFERENCE
    )

    interests: list[str] = Field(default_factory=list)
    special_requirements: str | None = None

    @field_validator("origin", "destination")
    @classmethod
    def validate_location(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Location cannot be empty")

        return value

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value):
        value = value.strip().upper()

        if len(value) != 3 or not value.isalpha():
            raise ValueError("Currency must be a three-letter code")

        return value