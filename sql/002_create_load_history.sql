CREATE TABLE IF NOT EXISTS ops.load_history (
    id            INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    file_hash     TEXT NOT NULL,
    file_name     TEXT NOT NULL,
    status        TEXT NOT NULL
                  CHECK (status IN ('running', 'succeeded', 'failed')),
    rows_read     INTEGER DEFAULT 0,
    rows_loaded   INTEGER DEFAULT 0,
    rows_rejected INTEGER DEFAULT 0,
    started_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at   TIMESTAMPTZ,
    error_message TEXT,

    CONSTRAINT chk_error_message_matches_status
        CHECK (
            (status = 'failed' AND error_message IS NOT NULL)
            OR (status <> 'failed' AND error_message IS NULL)
        )
);

CREATE UNIQUE INDEX IF NOT EXISTS one_success_per_file
    ON ops.load_history (file_hash)
    WHERE status = 'succeeded';