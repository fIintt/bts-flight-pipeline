from dataclasses import dataclass
from pathlib import Path
from typing import LiteralString, cast

import psycopg

from bts_flight_pipeline.configs.config import (
    require_env,
)

_DATABASE_CONNECT_TIMEOUT_SECONDS = 10
_DATABASE_LOCK_TIMEOUT_MS = 10_000


@dataclass(frozen=True)
class DatabaseSettings:
    user: str
    password: str
    host: str
    port: int
    name: str

    @classmethod
    def read_env(cls) -> DatabaseSettings:
        return cls(
            user=require_env("DB_USER"),
            password=require_env("DB_PASSWORD"),
            host=require_env("DB_HOST"),
            port=int(require_env("DB_PORT")),
            name=require_env("DB_NAME"),
        )


def connect_postgres(settings: DatabaseSettings | None = None) -> psycopg.Connection:
    settings = settings or DatabaseSettings.read_env()

    return psycopg.connect(
        host=settings.host,
        port=settings.port,
        dbname=settings.name,
        user=settings.user,
        password=settings.password,
        connect_timeout=_DATABASE_CONNECT_TIMEOUT_SECONDS,
        options=f"-c lock_timeout={_DATABASE_LOCK_TIMEOUT_MS}",  # millisecond
        autocommit=True,  # Preserve rejected runs
    )


def initialize_postgres(conn: psycopg.Connection, path: Path) -> None:
    with conn.transaction():
        for file in sorted(path.glob("*.sql")):
            conn.execute(cast(LiteralString, file.read_text(encoding="utf-8")))
