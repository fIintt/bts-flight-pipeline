CREATE TABLE IF NOT EXISTS ops.load_history (
    id            INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    file_hash   TEXT NOT NULL,
    file_name TEXT NOT NULL,
    status        TEXT NOT NULL
                  CHECK (status IN ('running', 'succeeded', 'failed')),
    rows_read     INTEGER,
    rows_loaded   INTEGER,
    rows_rejected INTEGER,
    started_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at   TIMESTAMPTZ,
    error_message TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS one_success_per_file
    ON ops.load_history (file_checksum)
    WHERE status = 'succeeded';