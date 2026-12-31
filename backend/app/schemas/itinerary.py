from datetime import date, datetime

from pydantic import BaseModel, Field, model_validator


class ItineraryActivity(BaseModel):
    title: str
    description: str
    location: str

    start_time: datetime | None = None
    end_time: datetime | None = None

    estimated_duration_minutes: int | None = Field(
        default=None,
        gt=0
    )

    related_attraction: str | None = None

    @model_validator(mode="after")
    def validate_time(self):
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                raise ValueError("End time must be after start time")

        return self


class ItineraryDay(BaseModel):
    day_number: int = Field(gt=0)

    date: date

    activities: list[ItineraryActivity] = Field(default_factory=list)


class ItineraryOutput(BaseModel):
    destination: str
    days: list[ItineraryDay] = Field(min_length=1)
    summary: str

    @model_validator(mode="after")
    def validate_days(self):
        if not self.days:
            raise ValueError("Itinerary must contain at least one day")

        expected_numbers = list(range(1, len(self.days) + 1))
        actual_numbers = [day.day_number for day in self.days]

        if actual_numbers != expected_numbers:
            raise ValueError("Day numbers must be consecutive, starting from 1")

        for previous, current in zip(self.days, self.days[1:]):
            if (current.date - previous.date).days != 1:
                raise ValueError("Itinerary dates must be consecutive")

        return self