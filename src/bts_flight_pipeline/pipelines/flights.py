import logging
from pathlib import Path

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
    file_hash = hash_file(path)
    
    existing_load_id = already_loaded(conn, file_hash)

    if existing_load_id:
        logger.info("Skipped %s (ingested) [load_id=%s]", path.name, existing_load_id)

        return None

    load_id = start_load(conn, file_hash, path.name)

    try:
        lf = extract_csv(path).with_columns(
            pl.lit(load_id, dtype=pl.Int32).alias("_load_id")
        )

        rows_read = lf.select(pl.len()).collect().item()

        with conn.transaction():
            rows_loaded = load_bronze_flights(conn, lf)

        finish_load(conn, load_id, rows_read, rows_loaded)

    except Exception as e:
        fail_load(conn, load_id, str(e))

        raise

    logger.info("Loaded %s (%s rows) [load_id=%s]", path.name, load_id, rows_loaded)

    return load_id
