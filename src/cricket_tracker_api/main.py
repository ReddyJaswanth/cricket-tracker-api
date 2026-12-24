from fastapi import FastAPI, HTTPException, Query, status

from cricket_tracker_api.config import settings
from cricket_tracker_api.models import (
    PlayerCreate,
    PlayerUpdate,
    PlayerResponse,
    VenueCoordinates,
    VenueWeather,
)

from cricket_tracker_api.clients import (
    fetch_venue_weather,
    fetch_many_venues_weather,
    ExternalAPIError,
)

app = FastAPI(title=settings.app_name)

_players: dict[int, PlayerResponse] = {}
_next_id = 1


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/players",
    response_model=PlayerResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["players"],
)
async def create_player(payload: PlayerCreate) -> PlayerResponse:
    global _next_id
    player = PlayerResponse(id=_next_id, **payload.model_dump())
    _players[_next_id] = player
    _next_id += 1
    return player


@app.get("/players", response_model=list[PlayerResponse], tags=["players"])
async def list_players(
    country: str | None = Query(default=None, description="Filter By Country"),
) -> list[PlayerResponse]:
    players = list(_players.values())
    if country:
        return [p for p in players if p.country.lower() == country.lower()]
    return players


@app.get("/players/{player_id}", tags=["players"])
async def get_player(player_id: int) -> PlayerResponse:
    player = _players.get(player_id)
    if player is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player {player_id} not found.",
        )
    return player


@app.patch("/players/{player_id}", response_model=PlayerResponse, tags=["players"])
async def update_player(player_id: int, payload: PlayerUpdate) -> PlayerResponse:
    existing = _players.get(player_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player {player_id} not found.",
        )
    updated = existing.model_copy(update=payload.model_dump(exclude_unset=True))
    _players[player_id] = updated
    return updated


@app.delete(
    "/players/{player_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["players"]
)
async def delete_player(player_id: int) -> None:
    if player_id not in _players:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player {player_id} not found.",
        )
    del _players[player_id]


@app.post("/venues/weather", response_model=list[VenueWeather], tags=["venues"])
async def get_venues_weather(venues: list[VenueCoordinates]) -> list[VenueWeather]:
    try:
        return await fetch_many_venues_weather(venues)
    except ExternalAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
