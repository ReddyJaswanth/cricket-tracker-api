import asyncio

import httpx

from cricket_tracker_api.config import settings
from cricket_tracker_api.models import VenueCoordinates, VenueWeather

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


class ExternalAPIError(RuntimeError):
    """Raised when an external HTTP call fails or returns unexpected data"""


async def fetch_venue_weather(
    client: httpx.AsyncClient, coords: VenueCoordinates
) -> VenueWeather:
    """Fetch current weather for a single venue"""

    params = {
        "latitude": coords.latitude,
        "longitude": coords.longitude,
        "current": "temperature_2m,wind_speed_10m,is_day",
    }

    try:
        response = await client.get(OPEN_METEO_URL, params=params)
        response.raise_for_status()
        current = response.json()["current"]
    except httpx.TimeoutException as exc:
        raise ExternalAPIError(
            f"Timed out fetching weather for {coords.venue}"
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise ExternalAPIError(
            f"HTTP {exc.response.status_code} for {coords.venue}"
        ) from exc
    except (KeyError, ValueError) as exc:
        raise ExternalAPIError(f"Malformed response for {coords.venue}") from exc

    return VenueWeather(
        venue=coords.venue,
        temperature_c=current["temperature_2m"],
        wind_speed_kmh=current["wind_speed_10m"],
        is_day=current["is_day"],
    )


async def fetch_many_venues_weather(
    venues: list[VenueCoordinates],
) -> list[VenueWeather]:
    """Fetch weather for multiple venues concurrently without blocking."""
    async with httpx.AsyncClient(timeout=settings.app_timeout_seconds) as client:
        tasks = [fetch_venue_weather(client, venue) for venue in venues]
        return await asyncio.gather(*tasks)
