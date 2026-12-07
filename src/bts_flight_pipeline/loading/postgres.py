import tempfile
from pathlib import Path

import polars as pl
import psycopg
from psycopg import sql


def load_bronze_flights(
    conn: psycopg.Connection, lf: pl.LazyFrame, chunk_size: int = 1024 * 1024
) -> int:
    query = sql.SQL(
        "COPY bronze.flights ({}) FROM STDIN WITH (FORMAT csv, HEADER true)"
    ).format(sql.SQL(", ").join(sql.Identifier(c) for c in lf.collect_schema().names()))

    with tempfile.TemporaryDirectory() as tmp:
        csv_path = Path(tmp) / "load.csv"

        lf.sink_csv(csv_path)  # Streams to disk, so memory stays small

        with conn.cursor() as cur:
            with cur.copy(query) as copy, csv_path.open("rb") as f:
                while chunk := f.read(chunk_size):
                    copy.write(chunk)
            return cur.rowcount
