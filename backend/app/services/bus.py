
async def search_buses(
    origin: str,
    destination: str,
    journey_date: str
):
    return {
        "mode": "BUS",
        "origin": origin,
        "destination": destination,
        "journey_date": journey_date,
        "status": "UNAVAILABLE",
        "provider": None,
        "message": (
            "Bus information is unavailable because "
            "no bus API provider is configured."
        ),
        "options": []
    }
