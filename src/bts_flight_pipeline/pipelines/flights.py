import hashlib
import logging
import time
from pathlib import Path

import polars as pl
import psycopg

from bts_flight_pipeline.configs.config import REJECTED_DIR
from bts_flight_pipeline.ingestion.extractor import extract_csv
from bts_flight_pipeline.ingestion.rejector import reject_file
from bts_flight_pipeline.loading.audit import (
    complete_load,
    create_load,
    fail_load,
    find_load,
    supersede_load,
)
from bts_flight_pipeline.loading.postgres import load_bronze_flights
from bts_flight_pipeline.models import PipelineError, ValidationError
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
                    reason="row count mismatch",
                    message=f"Row count mismatch: {rows_read} read, {rows_loaded} loaded",
                )

            supersede_load(conn, reporting_month, load_id)
            complete_load(conn, load_id, reporting_month, rows_read, rows_loaded)

    except Exception as err:
        if isinstance(err, ValidationError):
            reason = err.reason
            message = err.message

        else:
            reason = message = str(err)

        fail_load(conn, load_id, message)
        reject_file(path, REJECTED_DIR, message)

        logger.error(
            "Rejected %s (%s) [%.2fs]",
            path.name,
            reason,
            time.perf_counter() - start_time,
        )

        if isinstance(err, PipelineError):
            raise

        raise PipelineError() from err

    logger.info(
        "Loaded %s (%s rows) [load_id=%s] [%.2fs]",
        path.name,
        rows_loaded,
        load_id,
        time.perf_counter() - start_time,
    )

    return load_id
