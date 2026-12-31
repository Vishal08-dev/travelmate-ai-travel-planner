
import asyncio
import httpx


OVERPASS_ENDPOINTS = [
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]


def build_query(latitude: float, longitude: float, radius: int) -> str:
    return f"""
    [out:json][timeout:30];

    (
      nwr(around:{radius},{latitude},{longitude})["tourism"~"attraction|museum|viewpoint"];
      nwr(around:{radius},{latitude},{longitude})["leisure"="park"];
      nwr(around:{radius},{latitude},{longitude})["historic"];
    );

    out center tags;
    """


async def fetch_overpass_data(query: str):
    errors = []

    async with httpx.AsyncClient(
        timeout=httpx.Timeout(45.0),
        headers={"User-Agent": "TravelMate/1.0"}
    ) as client:

        for endpoint in OVERPASS_ENDPOINTS:
            for attempt in range(2):
                try:
                    response = await client.post(
                        endpoint,
                        data={"data": query}
                    )
                    response.raise_for_status()

                    data = response.json()

                    if not isinstance(data, dict):
                        raise ValueError("Invalid Overpass response format.")

                    return data, endpoint

                except (
                    httpx.TimeoutException,
                    httpx.HTTPStatusError,
                    httpx.RequestError,
                    ValueError
                ) as error:
                    errors.append({
                        "provider": endpoint,
                        "attempt": attempt + 1,
                        "error": str(error)
                    })

                    retryable = (
                        isinstance(error, httpx.TimeoutException)
                        or isinstance(error, httpx.RequestError)
                        or (
                            isinstance(error, httpx.HTTPStatusError)
                            and error.response.status_code
                            in (429, 500, 502, 503, 504)
                        )
                    )

                    if not retryable:
                        break

                    if attempt == 0:
                        await asyncio.sleep(2)

    return None, errors


async def get_attractions(
    latitude: float,
    longitude: float,
    radius: int = 5000
):
    if not (-90 <= latitude <= 90):
        return {
            "status": "ERROR",
            "provider": "OpenStreetMap Overpass",
            "message": "Invalid latitude.",
            "attractions": []
        }

    if not (-180 <= longitude <= 180):
        return {
            "status": "ERROR",
            "provider": "OpenStreetMap Overpass",
            "message": "Invalid longitude.",
            "attractions": []
        }

    if not (100 <= radius <= 50000):
        return {
            "status": "ERROR",
            "provider": "OpenStreetMap Overpass",
            "message": "Radius must be between 100 and 50000 metres.",
            "attractions": []
        }

    query = build_query(latitude, longitude, radius)

    data, source = await fetch_overpass_data(query)

    if data is None:
        return {
            "status": "UNAVAILABLE",
            "provider": "OpenStreetMap Overpass",
            "message": "All configured Overpass endpoints failed.",
            "errors": source,
            "attractions": []
        }

    attractions = []

    for place in data.get("elements", []):
        tags = place.get("tags", {})

        name = (
            tags.get("name:en")
            or tags.get("name")
            or tags.get("name:ta")
        )

        if not name:
            continue

        if place.get("type") == "node":
            lat = place.get("lat")
            lon = place.get("lon")
        else:
            center = place.get("center", {})
            lat = center.get("lat")
            lon = center.get("lon")

        if lat is None or lon is None:
            continue

        attractions.append({
            "id": place.get("id"),
            "type": place.get("type"),
            "name": name,
            "latitude": lat,
            "longitude": lon,
            "category": (
                tags.get("tourism")
                or tags.get("historic")
                or tags.get("leisure")
            ),
            "description": (
                tags.get("description:en")
                or tags.get("description")
            ),
            "website": tags.get("website"),
            "wikidata": tags.get("wikidata"),
            "wikipedia": tags.get("wikipedia")
        })

    return {
        "status": "SUCCESS" if attractions else "NO_RESULTS",
        "provider": "OpenStreetMap Overpass",
        "source": source,
        "count": len(attractions),
        "attractions": attractions
    }
