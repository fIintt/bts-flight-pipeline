
import psycopg


def load_loaded_files(
    conn: psycopg.Connection, file_hash: str, file_name: str
) -> tuple[int, bool]:
    row = conn.execute(
        """
        INSERT INTO 
            loaded_files (file_hash, file_name)
        VALUES 
            (%s, %s)
        ON CONFLICT 
            (file_hash) 
        DO NOTHING
        RETURNING 
            id
        """,
        (file_hash, file_name),
    ).fetchone()

    if row:
        return row[0], True

    row = conn.execute(
        "SELECT id FROM loaded_files WHERE file_hash = %s", (file_hash,)
    ).fetchone()

    if row is None:
        raise RuntimeError(f"loaded_files row unavailable for hash {file_hash}")

    return row[0], False