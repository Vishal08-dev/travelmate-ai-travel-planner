
from datetime import date
import httpx


async def get_weather(latitude: float, longitude: float, forecast_date: str):
    """
    Retrieve weather from Open-Meteo.

    Open-Meteo's forecast endpoint supports up to 16 days ahead.
    Dates outside that range return UNAVAILABLE instead of raising an API error.
    """

    try:
        requested_date = date.fromisoformat(forecast_date)
    except ValueError:
        return {
            "status": "ERROR",
            "message": "Invalid forecast date. Use YYYY-MM-DD format.",
            "date": forecast_date
        }

    today = date.today()
    last_supported_date = today.replace()  # Start with today's date
    from datetime import timedelta
    last_supported_date = today + timedelta(days=16)

    if requested_date < today:
        return {
            "status": "UNAVAILABLE",
            "message": "Past weather data is not available through this forecast service.",
            "date": forecast_date,
            "provider": "Open-Meteo"
        }

    if requested_date > last_supported_date:
        return {
            "status": "UNAVAILABLE",
            "message": "Weather forecasts are available only up to 16 days ahead.",
            "date": forecast_date,
            "provider": "Open-Meteo"
        }

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "weather_code"
        ],
        "start_date": forecast_date,
        "end_date": forecast_date,
        "timezone": "auto"
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

        daily = data.get("daily", {})

        if not daily.get("time"):
            return {
                "status": "UNAVAILABLE",
                "message": "No weather data was returned by the provider.",
                "date": forecast_date,
                "provider": "Open-Meteo"
            }

        weather_codes = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Fog",
            48: "Depositing rime fog",
            51: "Light drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snow",
            80: "Rain showers",
            95: "Thunderstorm"
        }

        code = daily["weather_code"][0]

        return {
            "status": "SUCCESS",
            "date": daily["time"][0],
            "temperature_max": daily["temperature_2m_max"][0],
            "temperature_min": daily["temperature_2m_min"][0],
            "description": weather_codes.get(
                code, "Unknown weather condition"
            ),
            "provider": "Open-Meteo"
        }

    except httpx.HTTPError as error:
        return {
            "status": "UNAVAILABLE",
            "message": f"Weather provider request failed: {str(error)}",
            "date": forecast_date,
            "provider": "Open-Meteo"
        }
