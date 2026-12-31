import httpx


async def get_coordinates(city: str):
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 5,
        "language": "en",
        "format": "json"
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        response.raise_for_status()

        data = response.json()

    results = data.get("results", [])

    if not results:
        return []

    locations = []

    for place in results:
        locations.append({
            "name": place["name"],
            "country": place.get("country"),
            "latitude": place["latitude"],
            "longitude": place["longitude"]
        })

    return locations