
import os
import asyncio
from datetime import datetime, timezone

from dotenv import load_dotenv
from serpapi import GoogleSearch

load_dotenv()


def run_hotel_search(params):
    search = GoogleSearch(params)
    return search.get_dict()


async def search_accommodations(
    destination: str,
    check_in_date: str,
    check_out_date: str,
    adults: int = 2,
    children: int = 0,
    children_ages: list[int] | None = None
):
    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        raise ValueError("SERPAPI_KEY is missing")

    if children_ages is None:
        children_ages = []

    if len(children_ages) != children:
        raise ValueError(
            "Provide one age for each child."
        )

    params = {
        "engine": "google_hotels",
        "q": f"Hotels in {destination}",
        "check_in_date": check_in_date,
        "check_out_date": check_out_date,
        "adults": adults,
        "children": children,
        "children_ages": children_ages,
        "gl": "in",
        "hl": "en",
        "currency": "INR",
        "api_key": api_key
    }

    results = await asyncio.to_thread(
        run_hotel_search,
        params
    )

    if results.get("error"):
        raise ValueError(results["error"])

    properties = results.get("properties", [])

    retrieved_at = datetime.now(timezone.utc).isoformat()

    accommodations = []

    for hotel in properties:
        rate = hotel.get("rate_per_night") or {}
        total_rate = hotel.get("total_rate") or {}

        accommodations.append({
            "name": hotel.get("name"),
            "type": hotel.get("type"),
            "description": hotel.get("description"),
            "rating": hotel.get("overall_rating"),
            "reviews": hotel.get("reviews"),
            "price_per_night": rate.get("extracted_lowest"),
            "display_price_per_night": rate.get("display_price"),
            "total_price": total_rate.get("extracted_lowest"),
            "display_total_price": total_rate.get("display_price"),
            "currency": "INR",
            "location": hotel.get("gps_coordinates"),
            "amenities": hotel.get("amenities", []),
            "images": hotel.get("images", []),
            "property_token": hotel.get("property_token"),
            "source": "Google Hotels via SerpApi",
            "retrieved_at": retrieved_at
        })

    return {
        "destination": destination,
        "check_in_date": check_in_date,
        "check_out_date": check_out_date,
        "status": "SUCCESS" if accommodations else "NO_RESULTS",
        "provider": "SerpApi",
        "results_count": len(accommodations),
        "properties": accommodations
    }
