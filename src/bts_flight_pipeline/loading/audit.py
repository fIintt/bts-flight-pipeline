from datetime import date

import psycopg


def find_load(conn: psycopg.Connection, file_hash: str) -> int | None:
    row = conn.execute(
        """   
        SELECT
            id
        FROM
            ops.load_history
        WHERE
            file_hash = %s
            AND status = 'active'
        """,
        (file_hash,),
    ).fetchone()

    return row[0] if row is not None else None


def create_load(conn: psycopg.Connection, file_hash: str, file_name: str) -> int:
    row = conn.execute(
        """
        INSERT INTO
            ops.load_history (file_hash, file_name, status) 
        VALUES
            (%s, %s, 'running')
        RETURNING
            id
        """,
        (file_hash, file_name),
    ).fetchone()

    if row is None:
        raise RuntimeError("INSERT into ops.load_history returned no row")

    return row[0]


def complete_load(
    conn: psycopg.Connection,
    load_id: int,
    reporting_month: date,
    rows_read: int,
    rows_loaded: int,
) -> None:
    conn.execute(
        """
        UPDATE
            ops.load_history
        SET
            status = 'active',
            reporting_month = %s,
            rows_read = %s,
            rows_loaded = %s,
            finished_at = now()
        WHERE
            id = %s
        """,
        (reporting_month, rows_read, rows_loaded, load_id),
    )


def fail_load(conn: psycopg.Connection, load_id: int, error: str) -> None:
    conn.execute(
        """
        UPDATE
            ops.load_history
        SET
            status = 'rejected',
            error_message = %s,
            finished_at = now()
        WHERE
            id = %s
        """,
        (error, load_id),
    )


def supersede_load(
    conn: psycopg.Connection, reporting_month: date, load_id: int
) -> None:
    conn.execute(
        """
        UPDATE
            ops.load_history
        SET
            status = 'superseded'
        WHERE
            reporting_month = %s
            AND status = 'active'
            AND id <> %s
        """,
        (reporting_month, load_id),
    )
