# Cricket Tracker API

A FastAPI service for managing cricket player records in PostgreSQL and fetching concurrent venue weather snapshots from the Open-Meteo API.

## Features Implemented

- **Root & Health Check:** `GET /` greeting and `GET /health` service status endpoints.
- **Player CRUD (PostgreSQL):** Create, list (with optional case-insensitive `country` filter), retrieve, partially update (`PATCH`), and delete player records persisted in PostgreSQL via `psycopg` and `AsyncConnectionPool`.
- **Automatic Schema Initialization:** FastAPI `lifespan` opens the async connection pool on startup, creates the `players` table and `idx_players_country` index if needed, and closes the pool cleanly on shutdown.
- **Concurrent Venue Weather:** `POST /venues/weather` fetches current temperature, wind speed, and day/night status concurrently for multiple stadium coordinates via `httpx.AsyncClient` and Open-Meteo.
- **Configuration:** Environment-driven settings via `pydantic-settings` (`.env` support).

## Prerequisites

- Python `>=3.13`
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL 16+ (local installation or Docker)

## Setup

1. **Clone the repository and install dependencies:**
   ```powershell
   git clone https://github.com/ReddyJaswanth/cricket-tracker-api.git
   cd cricket-tracker-api
   uv sync
   ```

2. **Start PostgreSQL (example with Docker):**
   ```powershell
   docker run -d --name cricket-postgres `
     -e POSTGRES_USER=jaswanth `
     -e POSTGRES_PASSWORD=postgres `
     -e POSTGRES_DB=cricket_tracker `
     -v cricket_pgdata:/var/lib/postgresql/data `
     -p 5433:5432 `
     postgres:16-alpine
   ```
   *(If you use an existing local PostgreSQL instance instead, ensure the target database exists and update `DATABASE_URL` in `.env` accordingly.)*

3. **Configure environment variables:**
   Copy `.env.example` to `.env` (`.env` is gitignored) and adjust values if needed:
   ```powershell
   Copy-Item .env.example .env
   ```

   Supported settings from `src/cricket_tracker_api/config.py`:

   | Variable | Default | Description |
   | --- | --- | --- |
   | `APP_NAME` | `Cricket Tracker API` | FastAPI application title |
   | `APP_TIMEOUT_SECONDS` | `0.5` | HTTP timeout (seconds) for Open-Meteo requests (`5.0` in `.env.example`) |
   | `DATA_DIR` | `data` | Directory path reserved for local data |
   | `DATABASE_URL` | `postgresql://jaswanth:postgres@localhost:5433/cricket_tracker` | PostgreSQL connection string |

## Running the Server

Start the FastAPI development server with auto-reload:

```powershell
uv run uvicorn cricket_tracker_api.main:app --reload
```

> **Windows note:** Keep `--reload` enabled during local runs on Windows so Uvicorn uses `SelectorEventLoop` (required by `psycopg` async mode; without `--reload`, Uvicorn defaults to `ProactorEventLoop` on Windows).

- Base URL: `http://127.0.0.1:8000`
- Interactive API docs (Swagger UI): `http://127.0.0.1:8000/docs`
- Alternative docs (ReDoc): `http://127.0.0.1:8000/redoc`

## API Endpoints

| Method | Path | Description | Status Codes |
| --- | --- | --- | --- |
| `GET` | `/` | Root greeting | `200` |
| `GET` | `/health` | Service health check | `200` |
| `POST` | `/players` | Create a new player | `201`, `422` |
| `GET` | `/players` | List players (optional `?country=` filter) | `200` |
| `GET` | `/players/{player_id}` | Get a player by ID | `200`, `404` |
| `PATCH` | `/players/{player_id}` | Partially update a player | `200`, `404`, `422` |
| `DELETE` | `/players/{player_id}` | Delete a player | `204`, `404` |
| `POST` | `/venues/weather` | Fetch current weather for a list of venues | `200`, `422`, `502` |

### Usage Examples (PowerShell)

**Health check:**
```powershell
Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/health
```

**Create a player** (`role` must be `"batter"`, `"bowler"`, `"all-rounder"`, or `"wicketkeeper"`):
```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/players `
  -ContentType "application/json" `
  -Body '{"name": "Virat Kohli", "country": "India", "role": "batter"}'
```

**List players (optionally filtered by country):**
```powershell
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/players?country=India"
```

**Partially update a player:**
```powershell
Invoke-RestMethod -Method Patch -Uri http://127.0.0.1:8000/players/1 `
  -ContentType "application/json" `
  -Body '{"role": "all-rounder"}'
```

**Delete a player:**
```powershell
Invoke-RestMethod -Method Delete -Uri http://127.0.0.1:8000/players/1
```

**Fetch venue weather:**
```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/venues/weather `
  -ContentType "application/json" `
  -Body '[{"venue": "Uppal Stadium", "latitude": 17.4065, "longitude": 78.5505}]'
```

## Project Structure

```text
cricket-tracker-api/
├── src/cricket_tracker_api/
│   ├── __init__.py      # Package entrypoint
│   ├── clients.py       # Async Open-Meteo weather client & error handling
│   ├── config.py        # Pydantic Settings (.env configuration)
│   ├── db.py            # Async PostgreSQL pool, schema init, and player CRUD
│   ├── main.py          # FastAPI app, lifespan, and route definitions
│   ├── models.py        # Request/response Pydantic schemas
│   └── storage.py       # Unused placeholder (persistence handled in db.py)
├── tests/
│   └── test_clients.py  # Unit tests for Open-Meteo client with MockTransport
├── .env.example
├── pyproject.toml
└── uv.lock
```

## Development & Testing

Run the test suite and linter with `uv`:

```powershell
uv run pytest
uv run ruff check .
```
