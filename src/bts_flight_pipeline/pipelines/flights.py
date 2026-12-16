import hashlib
import logging
from pathlib import Path
import time

import polars as pl
import psycopg

from bts_flight_pipeline.ingestion.extractor import extract_csv
from bts_flight_pipeline.loading.audit import (
    find_load,
    create_load,
    fail_load,
    complete_load,
    supersede_load,
)
from bts_flight_pipeline.loading.postgres import load_bronze_flights
from bts_flight_pipeline.models import ValidationError
from bts_flight_pipeline.validation.flights import validate_flight_month

logger = logging.getLogger(__name__)

def _hash_file(path: Path, chunk_size: int = 1 << 20) -> str:
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(chunk_size), b""):
            sha256.update(chunk)

    return sha256.hexdigest()

def run_flight_pipeline(conn: psycopg.Connection, path: Path) -> int | None:
    start_time = time.perf_counter()

    file_hash = _hash_file(path)
    existing_load_id = find_load(conn, file_hash)

    if existing_load_id is not None:
        logger.info(
            "Skipped %s (already ingested) [load_id=%s] [%.2fs]",
            path.name,
            existing_load_id,
            time.perf_counter() - start_time,
        )

        return None

    lf = extract_csv(path)
    load_id = create_load(conn, file_hash, path.name)

    try:
        lf = lf.with_columns(pl.lit(load_id, dtype=pl.Int32).alias("_load_id"))
        rows_read = lf.select(pl.len()).collect().item()

        reporting_month = validate_flight_month(lf)

        with conn.transaction():
            rows_loaded = load_bronze_flights(conn, lf)

            if rows_read != rows_loaded:
                raise ValidationError(
                    type="row count mismatch",
                    message=f"Row count mismatch: {rows_read} read, {rows_loaded} loaded"
                )

            supersede_load(conn, reporting_month, load_id)
            complete_load(conn, load_id, reporting_month, rows_read, rows_loaded)

    except ValidationError as err:
        fail_load(conn, load_id, err.message)

        logger.error(
            "Rejected %s (%s) [%.2fs]",
            path.name,
            err.type,
            time.perf_counter() - start_time,
        )

        raise

    except Exception as e:
        if isinstance(e, ValidationError):
            type = e.type
            message = e.message

        else:
            type = message = str(e)

        fail_load(conn, load_id, message)

        logger.error(
            "Rejected %s (%s) [%.2fs]",
            path.name,
            type,
            time.perf_counter() - start_time,
        )

        raise

    logger.info(
        "Loaded %s (%s rows) [load_id=%s] [%.2fs]",
        path.name,
        rows_loaded,
        load_id,
        time.perf_counter() - start_time,
    )

    return load_id
