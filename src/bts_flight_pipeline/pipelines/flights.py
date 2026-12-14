import logging
from pathlib import Path
import time

import polars as pl
import psycopg

from bts_flight_pipeline.ingestion.extractor import extract_csv
from bts_flight_pipeline.loading.history import (
    already_loaded,
    fail_load,
    finish_load,
    start_load,
)
from bts_flight_pipeline.loading.postgres import load_bronze_flights
from bts_flight_pipeline.utils import hash_file

logger = logging.getLogger(__name__)


def run_flight_pipeline(conn: psycopg.Connection, path: Path) -> int | None:
    start_time = time.perf_counter()

    file_hash = hash_file(path)
    existing_load_id = already_loaded(conn, file_hash)

    if existing_load_id is not None:
        elapsed = time.perf_counter() - start_time

        logger.info(
            "Skipped %s (ingested) [load_id=%s] [%.2fs]",
            path.name,
            existing_load_id,
            elapsed,
        )

        return None

    load_id = start_load(conn, file_hash, path.name)

    try:
        lf = extract_csv(path).with_columns(
            pl.lit(load_id, dtype=pl.Int32).alias("_load_id")
        )

        rows_read = lf.select(pl.len()).collect().item()

        with conn.transaction():
            rows_loaded = load_bronze_flights(conn, lf)

            if rows_read != rows_loaded:
                raise ValueError(
                    f"Row count mismatch: {rows_read} read, {rows_loaded} loaded"
                )

            finish_load(conn, load_id, rows_read, rows_loaded)

    except Exception as e:
        fail_load(conn, load_id, str(e))

        raise

    elapsed = time.perf_counter() - start_time

    logger.info(
        "Loaded %s (%s rows) [load_id=%s] [%.2fs]",
        path.name,
        rows_loaded,
        load_id,
        elapsed,
    )

    return load_id
