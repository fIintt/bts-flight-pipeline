from pathlib import Path
from typing import LiteralString, cast

import psycopg

from bts_flight_pipeline.configs.config import setup_database_settings


def connect_postgres() -> psycopg.Connection:
    settings = setup_database_settings()

    return psycopg.connect(
        host=settings.host,
        port=settings.port,
        dbname=settings.name,
        user=settings.user,
        password=settings.password,
        connect_timeout=10,
        options="-c lock_timeout=10000",  # millisecond
        autocommit=True, # Preserve rejected runs
    )


def initialize_postgres(conn: psycopg.Connection, path: Path) -> None:
    with conn.transaction():
        for file in sorted(path.glob("*.sql")):
            conn.execute(cast(LiteralString, file.read_text(encoding="utf-8")))


