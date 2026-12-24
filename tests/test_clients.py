import httpx
import pytest

from cricket_tracker_api.clients import ExternalAPIError, fetch_venue_weather
from cricket_tracker_api.models import VenueCoordinates


@pytest.mark.asyncio
async def test_fetch_venue_weather_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "current": {"temperature_2m": 31.5, "wind_speed_10m": 12.0, "is_day": 1}
            },
        )

    transport = httpx.MockTransport(handler)
    coords = VenueCoordinates(
        venue="Uppal Stadium", latitude=17.4065, longitude=78.5505
    )

    async with httpx.AsyncClient(transport=transport) as client:
        weather = await fetch_venue_weather(client, coords)

    assert weather.venue == "Uppal Stadium"
    assert weather.temperature_c == 31.5
    assert weather.wind_speed_kmh == 12.0
    assert weather.is_day is True


@pytest.mark.asyncio
async def test_fetch_venue_weather_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="Service Unavailable")

    transport = httpx.MockTransport(handler)
    coords = VenueCoordinates(
        venue="Wankhede Stadium", latitude=18.9389, longitude=72.8258
    )

    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(ExternalAPIError, match="HTTP 503"):
            await fetch_venue_weather(client, coords)
