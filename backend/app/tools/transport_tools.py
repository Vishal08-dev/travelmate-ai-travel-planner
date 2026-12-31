
from langchain.tools import tool

from app.services.road import get_car_route_by_city
from app.services.flight import search_flights
from app.services.train import search_trains, search_stations
from app.services.bus import search_buses


@tool
async def get_car_route(origin: str, destination: str):
    """Get estimated driving distance and duration between two cities."""

    try:
        result = await get_car_route_by_city(origin, destination)

        if result is None:
            return {
                "mode": "CAR",
                "status": "NO_RESULTS",
                "message": "No driving route found."
            }

        return {
            "mode": "CAR",
            "status": "SUCCESS",
            **result
        }

    except Exception as error:
        return {
            "mode": "CAR",
            "status": "ERROR",
            "message": str(error)
        }


@tool
async def search_flight_options(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    return_date: str | None = None
):
    """Search flight options. Return structured provider results."""

    try:
        result = await search_flights(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            adults=adults,
            return_date=return_date
        )

        if not result.get("outbound_options"):
            return {
                "mode": "FLIGHT",
                "status": "NO_RESULTS",
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "return_date": return_date,
                "message": "No flight options were returned by the provider."
            }

        return {
            "mode": "FLIGHT",
            "status": "SUCCESS",
            **result
        }

    except Exception as error:
        return {
            "mode": "FLIGHT",
            "status": "ERROR",
            "origin": origin,
            "destination": destination,
            "message": str(error)
        }


@tool
async def search_train_options(
    origin: str,
    destination: str,
    journey_date: str
):
    """Search trains using exact railway station codes."""

    try:
        result = await search_trains(
            origin=origin,
            destination=destination,
            journey_date=journey_date
        )

        return {
            "mode": "TRAIN",
            "status": "SUCCESS",
            "data": result
        }

    except Exception as error:
        return {
            "mode": "TRAIN",
            "status": "ERROR",
            "message": str(error)
        }


@tool
async def search_train_stations(query: str):
    """Find railway stations matching a city or station name."""

    try:
        result = await search_stations(query)

        if not result:
            return {
                "status": "NOT_FOUND",
                "query": query,
                "stations": []
            }

        return {
            "status": "SUCCESS",
            "query": query,
            "stations": result
        }

    except Exception as error:
        return {
            "status": "ERROR",
            "query": query,
            "message": str(error)
        }


@tool
async def search_bus_options(
    origin: str,
    destination: str,
    journey_date: str
):
    """Check bus availability through the configured provider."""

    try:
        result = await search_buses(
            origin,
            destination,
            journey_date
        )

        return result

    except Exception as error:
        return {
            "mode": "BUS",
            "status": "ERROR",
            "message": str(error)
        }


transport_tools = [
    get_car_route,
    search_flight_options,
    search_train_options,
    search_train_stations,
    search_bus_options
]
