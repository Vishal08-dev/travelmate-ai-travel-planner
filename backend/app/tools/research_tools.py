
from langchain.tools import tool

from app.services.geocoding import get_coordinates
from app.services.weather import get_weather
from app.services.attractions import get_attractions


@tool
async def find_city_coordinates(city: str):
    """Find geographic coordinates for the requested destination city."""
    return await get_coordinates(city)


@tool
async def get_destination_weather(
    latitude: float,
    longitude: float,
    forecast_date: str
):
    """Retrieve weather for the destination and requested travel date."""
    return await get_weather(latitude, longitude, forecast_date)


@tool
async def find_nearby_attractions(
    latitude: float,
    longitude: float,
    radius: int = 5000
):
    """
    Find named tourist attractions, museums, viewpoints, parks and
    historic places around the supplied coordinates.
    """
    return await get_attractions(latitude, longitude, radius)


research_tools = [
    find_city_coordinates,
    get_destination_weather,
    find_nearby_attractions
]
