
import httpx
from app.services.geocoding import get_coordinates

async def get_car_route(
    origin_latitude: float,
    origin_longitude: float,
    destination_latitude: float,
    destination_longitude: float
):
    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{origin_longitude},{origin_latitude};"
        f"{destination_longitude},{destination_latitude}"
    )

    params = {
        "overview": "false"
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    if data.get("code") != "Ok" or not data.get("routes"):
        return None

    route = data["routes"][0]

    return {
        "distance_km": round(route["distance"] / 1000, 2),
        "duration_minutes": round(route["duration"] / 60, 2),
        "provider": "OSRM",
        "is_estimate": True
    }

async def get_car_route_by_city(origin: str, destination: str):

    origin_results = await get_coordinates(origin)
    destination_results = await get_coordinates(destination)

    if not origin_results or not destination_results:
        return None

    origin_location = origin_results[0]
    destination_location = destination_results[0]

    route = await get_car_route(
        origin_location["latitude"],
        origin_location["longitude"],
        destination_location["latitude"],
        destination_location["longitude"]
    )

    if route is None:
        return None

    return {
        "origin": origin_location["name"],
        "destination": destination_location["name"],
        **route
    }
