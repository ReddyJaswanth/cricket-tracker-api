from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Cricket Tracker API"
    app_timeout_seconds: float = 0.5
    data_dir: Path = Path("data")
    database_url: str = "postgresql://jaswanth:postgres@localhost:5433/cricket_tracker"


settings = Settings()
