import os
import asyncio
import re
from pathlib import Path

from dotenv import load_dotenv
from serpapi import GoogleSearch


# Load environment variables
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_PATH)


# IMPORTANT: This must be a normal synchronous function.
def _search_airports(city: str):
    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        raise ValueError("SERPAPI_KEY is missing from .env")

    params = {
        "engine": "google_flights_autocomplete",
        "q": city,
        "gl": "in",
        "hl": "en",
        "exclude_regions": "true",
        "api_key": api_key
    }

    return GoogleSearch(params).get_dict()


# This function is asynchronous.
async def search_airports(city: str):

    city = city.strip()

    if not city:
        return {
            "status": "ERROR",
            "message": "City name cannot be empty.",
            "locations": []
        }

    try:
        # Run synchronous API request in a separate thread.
        results = await asyncio.to_thread(_search_airports, city)

        suggestions = results.get("suggestions", [])
        locations = []

        requested_city = city.split(",")[0].strip().casefold()

        for suggestion in suggestions:

            if suggestion.get("type") != "city":
                continue

            result_city = suggestion.get("name", "").split(",")[0].strip()

            # Only accept exact city-name matches.
            if result_city.casefold() != requested_city:
                continue

            airports = []

            for airport in suggestion.get("airports", []):

                iata_code = airport.get("id", "")

                # Exclude railway stations and invalid codes.
                if not re.fullmatch(r"[A-Z]{3}", iata_code):
                    continue

                airports.append({
                    "airport_name": airport.get("name"),
                    "iata_code": iata_code,
                    "city": airport.get("city"),
                    "distance": airport.get("distance")
                })

            if airports:
                locations.append({
                    "city": suggestion.get("name"),
                    "description": suggestion.get("description"),
                    "location_id": suggestion.get("id"),
                    "airports": airports
                })

        if not locations:
            return {
                "status": "NOT_FOUND",
                "message": f"No exact city match with airports found for {city}.",
                "locations": []
            }

        return {
            "status": "SUCCESS",
            "searched_city": city,
            "locations": locations,
            "provider": "SerpApi Google Flights Autocomplete"
        }

    except Exception as error:
        return {
            "status": "ERROR",
            "message": str(error),
            "locations": []
        }