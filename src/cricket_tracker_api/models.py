from typing import Literal

from pydantic import BaseModel, Field


class VenueCoordinates(BaseModel):
    """Input Coordinates for a cricket venue"""

    venue: str = Field(min_length=1)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)


class VenueWeather(BaseModel):
    """Validated weather snapshot returned from the external API."""

    venue: str
    temperature_c: float
    wind_speed_kmh: float
    is_day: bool


class PlayerCreate(BaseModel):
    """Payload to track a new player"""

    name: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=2, max_length=60)
    role: Literal["batter", "bowler", "all-rounder", "wicketkeeper"]


class PlayerUpdate(BaseModel):
    """Fields allowed when updating a player."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    country: str | None = Field(default=None, min_length=2, max_length=60)
    role: Literal["batter", "bowler", "all-rounder", "wicketkeeper"] | None = None


class PlayerResponse(PlayerCreate):
    """Player returned to API callers (includes server-assigned ID)."""

    id: int
