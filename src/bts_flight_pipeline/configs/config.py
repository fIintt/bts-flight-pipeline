import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"
REJECTED_DIR = PROJECT_ROOT / "data" / "rejected"

SQL_DIR = PROJECT_ROOT / "sql"


def require_env(name: str) -> str:
    value = os.environ.get(name)

    if not value or not value.strip():
        raise ValueError(f"Required environment variable {name!r} is missing or empty")

    return value
