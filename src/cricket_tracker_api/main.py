from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, status

from cricket_tracker_api.clients import (
    ExternalAPIError,
    fetch_many_venues_weather,
)
from cricket_tracker_api.config import settings
from cricket_tracker_api.db import (
    create_player_db,
    delete_player_db,
    get_player_db,
    init_db,
    list_players_db,
    pool,
    update_player_db,
)
from cricket_tracker_api.models import (
    PlayerCreate,
    PlayerResponse,
    PlayerUpdate,
    VenueCoordinates,
    VenueWeather,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await pool.open()
    await init_db()
    yield
    await pool.close()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

# _players: dict[int, PlayerResponse] = {}
# _next_id = 1


@app.get("/")
async def root():
    return {"message": "Hello World"}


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
    return await create_player_db(payload)


@app.get("/players", response_model=list[PlayerResponse], tags=["players"])
async def list_players(
    country: str | None = Query(default=None, description="Filter By Country"),
) -> list[PlayerResponse]:
    return await list_players_db(country)


@app.get("/players/{player_id}", tags=["players"])
async def get_player(player_id: int) -> PlayerResponse:
    player = await get_player_db(player_id)
    if player is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player {player_id} not found.",
        )
    return player


@app.patch("/players/{player_id}", response_model=PlayerResponse, tags=["players"])
async def update_player(player_id: int, payload: PlayerUpdate) -> PlayerResponse:
    updated = await update_player_db(player_id, payload)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player {player_id} not found.",
        )
    return updated


@app.delete(
    "/players/{player_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["players"]
)
async def delete_player(player_id: int) -> None:
    deleted = await delete_player_db(player_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player {player_id} not found.",
        )


@app.post("/venues/weather", response_model=list[VenueWeather], tags=["venues"])
async def get_venues_weather(venues: list[VenueCoordinates]) -> list[VenueWeather]:
    try:
        return await fetch_many_venues_weather(venues)
    except ExternalAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
