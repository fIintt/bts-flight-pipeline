from bts_flight_pipeline.config import BRONZE_DIR, SQL_DIR
from bts_flight_pipeline.db import connect_postgres, initialize_postgres
from bts_flight_pipeline.pipelines.flights import run_flight_pipeline


def main():
    with connect_postgres() as conn:
        initialize_postgres(conn, SQL_DIR)
        
        run_flight_pipeline(conn, BRONZE_DIR / "ontime_2026_01.csv")

if __name__ == "__main__":
    main()