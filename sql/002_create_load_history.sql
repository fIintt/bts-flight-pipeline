CREATE TABLE IF NOT EXISTS ops.load_history (
    id              INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    file_hash       TEXT NOT NULL,
    file_name       TEXT NOT NULL,
    reporting_month DATE,
    status          TEXT NOT NULL
                        CHECK (status IN ('running', 'active', 'rejected', 'superseded')),
    rows_read       INTEGER DEFAULT 0,
    rows_loaded     INTEGER DEFAULT 0,
    rows_rejected   INTEGER DEFAULT 0,
    started_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at     TIMESTAMPTZ,
    error_message   TEXT,

    CONSTRAINT chk_error_message_matches_status
        CHECK (
            (status = 'rejected' AND error_message IS NOT NULL)
            OR (status <> 'rejected' AND error_message IS NULL)
        ),

    CONSTRAINT chk_reporting_month_required
        CHECK (status IN ('running', 'rejected') OR reporting_month IS NOT NULL)
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_active_file_hash
    ON ops.load_history (file_hash)
        WHERE status = 'active';

CREATE UNIQUE INDEX IF NOT EXISTS uq_active_reporting_month
    ON ops.load_history (reporting_month)
        WHERE status = 'active';