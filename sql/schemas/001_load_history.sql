CREATE SCHEMA IF NOT EXISTS meta;

CREATE TABLE meta.load_history (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_file   TEXT NOT NULL,
    status        TEXT NOT NULL CHECK (status IN ('running', 'succeeded', 'failed')),
    rows_read     BIGINT,
    rows_loaded   BIGINT,
    started_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at   TIMESTAMPTZ,
    error_message TEXT
);