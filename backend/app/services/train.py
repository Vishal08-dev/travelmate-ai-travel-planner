
import os
import httpx

from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://ir.railcore.tech/v1"


async def search_trains(
    origin: str,
    destination: str,
    journey_date: str
):
    api_key = os.getenv("RAILCORE_API_KEY")

    if not api_key:
        raise ValueError("RAILCORE_API_KEY is missing")

    url = f"{BASE_URL}/routes/trains"

    params = {
        "from": origin,
        "to": destination,
        "date": journey_date,
        "quota": "GN",
        "match": "station",
        "trains": "all"
    }

    headers = {
        "X-RailCore-Key": api_key
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(
            url,
            params=params,
            headers=headers
        )

        response.raise_for_status()
        data = response.json()

    if not data.get("success"):
        raise ValueError(data.get("error", "Train search failed"))

    return data


async def search_stations(query: str, limit: int = 5):

    api_key = os.getenv("RAILCORE_API_KEY")

    if not api_key:
        raise ValueError("RAILCORE_API_KEY is missing")

    url = f"{BASE_URL}/stations/search"

    params = {
        "q": query,
        "limit": limit
    }

    headers = {
        "X-RailCore-Key": api_key
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(
            url,
            params=params,
            headers=headers
        )

        response.raise_for_status()
        data = response.json()

    if not data.get("success"):
        raise ValueError("Station search failed")

    return data["data"].get("results", [])
