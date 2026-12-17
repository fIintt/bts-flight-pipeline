create table if not exists ops.load_history (
    id              integer generated always as identity primary key,
    file_hash       text not null,
    file_name       text not null,
    reporting_month date,
    status          text not null
                        check (status in ('running', 'active', 'rejected', 'superseded')),
    rows_read       integer default 0,
    rows_loaded     integer default 0,
    rows_rejected   integer default 0,
    started_at      timestamptz not null default now(),
    finished_at     timestamptz,
    error_message   text,

    constraint chk_error_message_matches_status
        check (
            (status = 'rejected' and error_message is not null)
            or (status <> 'rejected' and error_message is null)
        ),

    constraint chk_reporting_month_required
        check (status in ('running', 'rejected') or reporting_month is not null)
);

create unique index if not exists uq_active_file_hash
    on ops.load_history (file_hash)
        where status = 'active';

create unique index if not exists uq_active_reporting_month
    on ops.load_history (reporting_month)
        where status = 'active';