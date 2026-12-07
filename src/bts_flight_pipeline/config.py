import os
from pathlib import Path

from dotenv import load_dotenv

from bts_flight_pipeline.models import DatabaseSettings

PROJECT_ROOT = Path(__file__).resolve().parents[2]

BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"
REJECTED_DIR = PROJECT_ROOT / "data" / "rejected"

SQL_DIR = PROJECT_ROOT / "sql"


def require_env(name: str) -> str:
    value = os.environ.get(name)

    if not value or not value.strip():
        raise ValueError(f"Required environment variable {name!r} is missing or empty")

    return value


def setup_database_settings() -> DatabaseSettings:
    load_dotenv(PROJECT_ROOT / ".env")

    return DatabaseSettings(
        user=require_env("DB_USER"),
        password=require_env("DB_PASSWORD"),
        host=require_env("DB_HOST"),
        port=int(require_env("DB_PORT")),
        name=require_env("DB_NAME"),
    )
