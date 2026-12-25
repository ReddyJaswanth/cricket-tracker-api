from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from cricket_tracker_api.config import settings
from cricket_tracker_api.models import PlayerCreate, PlayerResponse, PlayerUpdate

# Single shared async connection pool for the app lifecycle
pool = AsyncConnectionPool(
    conninfo=settings.database_url,
    open=False,  # Opened cleanly inside FastAPI lifespan
    kwargs={"row_factory": dict_row},
)


async def init_db() -> None:
    """Create tables and indexes if they do not already exist."""
    async with pool.connection() as conn, conn.cursor() as cur:
        await cur.execute(
            """
                CREATE TABLE IF NOT EXISTS players (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    country VARCHAR(60) NOT NULL,
                    role VARCHAR(30) NOT NULL CHECK (
                        role IN ('batter', 'bowler', 'all-rounder', 'wicketkeeper')
                    ),
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
        )
        await cur.execute(
            """
                CREATE INDEX IF NOT EXISTS idx_players_country
                ON players (LOWER(country));
                """
        )


async def create_player_db(payload: PlayerCreate) -> PlayerResponse:
    async with pool.connection() as conn, conn.cursor() as cur:
        await cur.execute(
            """
                INSERT INTO players (name, country, role)
                VALUES (%s, %s, %s)
                RETURNING id, name, country, role;
                """,
            (payload.name, payload.country, payload.role),
        )
        row = await cur.fetchone()
    return PlayerResponse(**row)


async def list_players_db(country: str | None = None) -> list[PlayerResponse]:
    async with pool.connection() as conn, conn.cursor() as cur:
        if country:
            await cur.execute(
                """
                    SELECT id, name, country, role
                    FROM players
                    WHERE LOWER(country) = LOWER(%s)
                    ORDER BY id;
                    """,
                (country,),
            )
        else:
            await cur.execute(
                "SELECT id, name, country, role FROM players ORDER BY id;"
            )
        rows = await cur.fetchall()
    return [PlayerResponse(**row) for row in rows]


async def get_player_db(player_id: int) -> PlayerResponse | None:
    async with pool.connection() as conn, conn.cursor() as cur:
        await cur.execute(
            "SELECT id, name, country, role FROM players WHERE id = %s;",
            (player_id,),
        )
        row = await cur.fetchone()
    return PlayerResponse(**row) if row else None


async def update_player_db(
    player_id: int,
    payload: PlayerUpdate,
) -> PlayerResponse | None:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return await get_player_db(player_id)

    # Column names come from PlayerUpdate keys (safe, validated by Pydantic)
    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values = [*updates.values(), player_id]

    async with pool.connection() as conn, conn.cursor() as cur:
        await cur.execute(
            f"""
                UPDATE players
                SET {set_clause}
                WHERE id = %s
                RETURNING id, name, country, role;
                """,
            values,
        )
        row = await cur.fetchone()
    return PlayerResponse(**row) if row else None


async def delete_player_db(player_id: int) -> bool:
    async with pool.connection() as conn, conn.cursor() as cur:
        await cur.execute(
            "DELETE FROM players WHERE id = %s RETURNING id;",
            (player_id,),
        )
        deleted = await cur.fetchone()
    return deleted is not None
