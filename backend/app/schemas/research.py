from datetime import date
from pydantic import BaseModel, Field, HttpUrl

from .common import SourceMetadata


class WeatherInfo(BaseModel):
    location: str
    forecast_date: date

    temperature_max: float | None = None
    temperature_min: float | None = None

    weather_description: str | None = None

    source_metadata: SourceMetadata


class Attraction(BaseModel):
    name: str
    location: str | None = None

    description: str | None = None

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    category: str | None = None

    website: HttpUrl | None = None
    wikipedia_ref: str | None = None

    source_metadata: SourceMetadata


class ResearchOutput(BaseModel):
    destination: str

    weather: list[WeatherInfo] = Field(default_factory=list)

    attractions: list[Attraction] = Field(default_factory=list)