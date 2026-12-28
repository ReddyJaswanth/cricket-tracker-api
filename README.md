# Cricket Tracker API

FastAPI service for managing cricket players in PostgreSQL and fetching concurrent venue weather snapshots from Open-Meteo.

## Features

- **Root & Health Check:** `GET /` greeting and `GET /health` service status endpoints.
- **Player CRUD (PostgreSQL):** Create, list (with optional case-insensitive `country` filter), retrieve, partially update (`PATCH`), and delete player records persisted in PostgreSQL via `psycopg` and `AsyncConnectionPool`.
- **Automatic Schema Initialization:** FastAPI `lifespan` opens the async connection pool on startup, creates the `players` table and `idx_players_country` index if needed, and closes the pool cleanly on shutdown.
- **Concurrent Venue Weather:** `POST /venues/weather` fetches current temperature, wind speed, and day/night status concurrently for multiple stadium coordinates via `httpx.AsyncClient` and Open-Meteo.
- **Configuration:** Environment-driven settings via `pydantic-settings` (`.env` support).
- **Docker & Compose Support:** Production `Dockerfile` (multi-step `uv sync` build) and `docker-compose.yml` orchestrating the `api` and healthchecked `db` (`postgres:16-alpine`) services.
- **GitHub Actions CI:** Automated workflow in `.github/workflows/ci.yml` running `ruff check`, `ruff format --check`, and `pytest` on pushes and pull requests to `main`.

---

## Quick Start

**Endpoints once running:** API `http://127.0.0.1:8000` · Swagger `/docs` · ReDoc `/redoc`

### Option A: Docker Compose *(Recommended)*
**Requires:** Docker Engine / Docker Desktop with Compose.

```powershell
docker compose up --build -d
```

Starts `cricket-postgres` (`postgres:16-alpine`, `pg_isready` healthcheck, named volume, host port `5433` / internal `db:5432`) and waits until it is healthy before starting `cricket-api` on port `8000`. Override `POSTGRES_USER` (`jaswanth`), `POSTGRES_PASSWORD` (`postgres`), or `POSTGRES_DB` (`cricket_tracker`) via `.env` or your shell.

```powershell
docker compose ps          # Check container status
docker compose logs -f api # Follow API logs
docker compose down        # Stop containers (keeps database volume)
```

### Option B: Local Development
**Requires:** Python `>=3.13`, [uv](https://docs.astral.sh/uv/), and PostgreSQL 16+ (local or Docker).

1. **Clone & install:**
   ```powershell
   git clone https://github.com/ReddyJaswanth/cricket-tracker-api.git
   cd cricket-tracker-api
   uv sync
   ```
2. **Start PostgreSQL** *(skip if using an existing local instance with the target DB created)*:
   ```powershell
   docker run -d --name cricket-postgres `
     -e POSTGRES_USER=jaswanth -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=cricket_tracker `
     -v cricket_pgdata:/var/lib/postgresql/data -p 5433:5432 postgres:16-alpine
   ```
3. **Configure `.env`** (gitignored; copied from `.env.example`):
   ```powershell
   Copy-Item .env.example .env
   ```
4. **Run the server:**
   ```powershell
   uv run uvicorn cricket_tracker_api.main:app --reload
   ```
   > **Windows note:** Keep `--reload` enabled locally so Uvicorn uses `SelectorEventLoop` (required by `psycopg` async mode; without `--reload`, Uvicorn defaults to `ProactorEventLoop`).

---

## Configuration

Settings in `src/cricket_tracker_api/config.py`:

| Variable | Default | Description |
| --- | --- | --- |
| `APP_NAME` | `Cricket Tracker API` | FastAPI application title |
| `APP_TIMEOUT_SECONDS` | `0.5` | Open-Meteo HTTP timeout in seconds (`5.0` in `.env.example`) |
| `DATA_DIR` | `data` | Reserved local data directory path |
| `DATABASE_URL` | `postgresql://jaswanth:postgres@localhost:5433/cricket_tracker` | PostgreSQL connection string |

---

## API Reference

| Method | Path | Description | Status Codes |
| --- | --- | --- | --- |
| `GET` | `/` | Root greeting | `200` |
| `GET` | `/health` | Service health check | `200` |
| `POST` | `/players` | Create a player | `201`, `422` |
| `GET` | `/players` | List players (optional `?country=` filter) | `200` |
| `GET` | `/players/{player_id}` | Get a player by ID | `200`, `404` |
| `PATCH` | `/players/{player_id}` | Partially update a player | `200`, `404`, `422` |
| `DELETE` | `/players/{player_id}` | Delete a player | `204`, `404` |
| `POST` | `/venues/weather` | Fetch current weather for venues | `200`, `422`, `502` |

### PowerShell Examples

```powershell
# Health check
Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/health

# Create a player (role: "batter" | "bowler" | "all-rounder" | "wicketkeeper")
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/players `
  -ContentType "application/json" `
  -Body '{"name": "Virat Kohli", "country": "India", "role": "batter"}'

# List players (optional ?country= filter)
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/players?country=India"

# Partially update a player
Invoke-RestMethod -Method Patch -Uri http://127.0.0.1:8000/players/1 `
  -ContentType "application/json" `
  -Body '{"role": "all-rounder"}'

# Delete a player
Invoke-RestMethod -Method Delete -Uri http://127.0.0.1:8000/players/1

# Fetch venue weather
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/venues/weather `
  -ContentType "application/json" `
  -Body '[{"venue": "Uppal Stadium", "latitude": 17.4065, "longitude": 78.5505}]'
```

---

## Project Structure & Testing

```text
cricket-tracker-api/
├── .github/workflows/ci.yml        # GitHub Actions CI (ruff + pytest)
├── src/cricket_tracker_api/
│   ├── __init__.py                 # Package entrypoint
│   ├── clients.py                  # Async Open-Meteo weather client
│   ├── config.py                   # Pydantic Settings (.env)
│   ├── db.py                       # Async PostgreSQL pool, schema init & CRUD
│   ├── main.py                     # FastAPI app, lifespan & routes
│   └── models.py                   # Pydantic schemas
├── tests/test_clients.py           # Open-Meteo client tests (MockTransport)
├── .dockerignore
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── uv.lock
```

Run the same checks executed by [.github/workflows/ci.yml](.github/workflows/ci.yml):

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
```
