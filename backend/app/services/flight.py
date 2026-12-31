import os
import re
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from serpapi import GoogleSearch

from app.services.airport import search_airports


# Load environment variables from backend/.env
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_PATH)


def run_serpapi_search(params):
    search = GoogleSearch(params)
    return search.get_dict()


async def resolve_flight_location(city: str) -> str:
    """
    Resolve a city name into a Google Flights location ID.

    Returns:
        A Google Knowledge Graph location ID or an existing IATA code.
    """

    city = city.strip()

    if not city:
        raise ValueError("City name cannot be empty.")

    # Allow an airport code or Google location ID directly.
    if re.fullmatch(r"[A-Z]{3}", city):
        return city

    if re.fullmatch(r"/[mg]/[A-Za-z0-9_-]+", city):
        return city

    result = await search_airports(city)

    if result.get("status") != "SUCCESS":
        raise ValueError(
            result.get("message", f"Could not resolve airport location for {city}.")
        )

    locations = result.get("locations", [])

    if len(locations) != 1:
        raise ValueError(
            f"Multiple matching locations found for {city}. "
            "Please provide a more specific city name."
        )

    location_id = locations[0].get("location_id")

    if not location_id:
        raise ValueError(f"No valid location ID found for {city}.")

    return location_id


def extract_flights(results):
    """
    Extract flight options from SerpApi results.
    Combines best_flights and other_flights.
    """

    options = (
        results.get("best_flights", [])
        + results.get("other_flights", [])
    )

    flight_options = []

    for option in options:

        segments = option.get("flights", [])

        if not segments:
            continue

        first = segments[0]
        last = segments[-1]

        departure_airport = first.get("departure_airport", {})
        arrival_airport = last.get("arrival_airport", {})

        flight_options.append({
            "airline": first.get("airline"),
            "flight_number": first.get("flight_number"),

            "departure_airport": departure_airport.get("name"),
            "arrival_airport": arrival_airport.get("name"),

            "departure_time": departure_airport.get("time"),
            "arrival_time": arrival_airport.get("time"),

            "duration_minutes": option.get("total_duration"),
            "price": option.get("price"),

            "stops": len(segments) - 1,
            "currency": "INR",

            "departure_token": option.get("departure_token"),
            "segments": segments
        })

    return flight_options


async def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    return_date: str | None = None
):
    """
    Search one-way or round-trip flights using dynamically
    resolved city locations.
    """

    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        raise ValueError("SERPAPI_KEY is missing")

    # Resolve both cities concurrently.
    origin_id, destination_id = await asyncio.gather(
        resolve_flight_location(origin),
        resolve_flight_location(destination)
    )

    params = {
        "engine": "google_flights",
        "departure_id": origin_id,
        "arrival_id": destination_id,
        "outbound_date": departure_date,
        "type": "1" if return_date else "2",
        "adults": adults,
        "currency": "INR",
        "hl": "en",
        "api_key": api_key
    }

    if return_date:
        params["return_date"] = return_date

    results = await asyncio.to_thread(
        run_serpapi_search,
        params
    )

    if "error" in results:
        raise ValueError(results["error"])

    return {
        "origin": origin,
        "destination": destination,
        "origin_location_id": origin_id,
        "destination_location_id": destination_id,
        "outbound_options": extract_flights(results),
        "return_date": return_date
    }


async def search_return_flights(
    departure_token: str,
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str,
    adults: int = 1
):
    """
    Search return flights using the selected outbound flight's
    departure token.
    """

    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        raise ValueError("SERPAPI_KEY is missing")

    # Resolve both locations again.
    origin_id, destination_id = await asyncio.gather(
        resolve_flight_location(origin),
        resolve_flight_location(destination)
    )

    params = {
        "engine": "google_flights",
        "departure_id": origin_id,
        "arrival_id": destination_id,
        "outbound_date": departure_date,
        "return_date": return_date,
        "type": "1",
        "adults": adults,
        "currency": "INR",
        "hl": "en",
        "departure_token": departure_token,
        "api_key": api_key
    }

    results = await asyncio.to_thread(
        run_serpapi_search,
        params
    )

    if "error" in results:
        raise ValueError(results["error"])

    return {
        "return_options": extract_flights(results)
    }