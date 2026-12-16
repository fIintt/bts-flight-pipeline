import argparse
import logging
from pathlib import Path
import sys

from bts_flight_pipeline.configs.config import BRONZE_DIR, SQL_DIR
from bts_flight_pipeline.db import connect_postgres, initialize_postgres
from bts_flight_pipeline.configs.logging_config import configure_logging
from bts_flight_pipeline.pipelines.flights import run_flight_pipeline

logger = logging.getLogger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Load BTS on-time CSV files into the bronze layer."
    )
    parser.add_argument(
        "--path",
        type=Path,
        default=BRONZE_DIR,
        help="A CSV file, or a folder of CSV files",
    )
    path = parser.parse_args().path
    
    if path.is_file():
        files = [path]
    
    files = sorted(path.glob("*.csv"))

    if not files:
        logger.error("No CSV files found in %s", path)

        return 1

    configure_logging()

    logger.info("Starting...")

    loaded = skipped = rejected = 0

    with connect_postgres() as conn:
        initialize_postgres(conn, SQL_DIR)

        for file in files:
            try:
                load_id = run_flight_pipeline(conn, file)

            except Exception:
                rejected += 1

                continue

            if load_id is None:
                skipped += 1

            else:
                loaded += 1

                continue

    logger.info("Summary: %s loaded, %s skipped, %s rejected", loaded, skipped, rejected)

    return 1 if rejected else 0


if __name__ == "__main__":
    sys.exit(main())
