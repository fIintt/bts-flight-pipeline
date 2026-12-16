import argparse
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

from bts_flight_pipeline.configs.config import BRONZE_DIR, PROJECT_ROOT, SQL_DIR
from bts_flight_pipeline.configs.db import connect_postgres, initialize_postgres
from bts_flight_pipeline.configs.logging_config import configure_logging
from bts_flight_pipeline.models import PipelineError
from bts_flight_pipeline.pipelines.flights import run_flight_pipeline

logger = logging.getLogger(__name__)


def _find_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]

    return sorted(path.glob("*.csv"))


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")
    configure_logging()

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

    files = _find_files(path)

    if not files:
        logger.error("No CSV files found in %s", path)

        return 1

    logger.info("Starting...")

    loaded = skipped = rejected = 0

    with connect_postgres() as conn:
        initialize_postgres(conn, SQL_DIR)

        for file in files:
            try:
                load_id = run_flight_pipeline(conn, file)

            except PipelineError:
                rejected += 1

            else:
                if load_id is None:
                    skipped += 1

                else:
                    loaded += 1

    logger.info(
        "Summary: %s loaded, %s skipped, %s rejected", loaded, skipped, rejected
    )

    return 1 if rejected else 0


if __name__ == "__main__":
    sys.exit(main())
