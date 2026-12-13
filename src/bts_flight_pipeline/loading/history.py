import psycopg


def already_loaded(conn: psycopg.Connection, file_hash: str) -> int | None:
    row = conn.execute(
        """   
        SELECT
            id
        FROM
            ops.load_history
        WHERE
            file_hash = %s
            AND status = 'succeeded'
        """,
        (file_hash,),
    ).fetchone()

    return row[0] if row is not None else None


def start_load(conn: psycopg.Connection, file_hash: str, file_name: str) -> int:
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


def finish_load(
    conn: psycopg.Connection, load_id: int, rows_read: int, rows_loaded: int
) -> None:
    conn.execute(
        """
        UPDATE
            ops.load_history
        SET
            status = 'succeeded', rows_read = %s, rows_loaded = %s, finished_at = now()
        WHERE
            id = %s
        """,
        (rows_read, rows_loaded, load_id),
    )


def fail_load(conn: psycopg.Connection, load_id: int, error: str) -> None:
    conn.execute(
        """
        UPDATE
            ops.load_history
        SET
            status = 'failed', error_message = %s, finished_at = now()
        WHERE
            id = %s
        """,
        (error, load_id),
    )
