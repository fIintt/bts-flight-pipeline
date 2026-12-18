# Supersede files

- Derive the month from the data, not from the file name. Take it from the file's flight dates, and reject the file at the gate if it spans more than one month. This also catches a mislabelled download.
- Cost: If a newer file is loaded, followed by an older one, the older one wins.

# File-level validation

## Context

Bronze is append-only and should hold what the source sent. Loading a wrong or broken file is hard to undo, but dropping bad rows loses evidence and blocks reprocessing. Business rule: one file holds exactly one month.

## Decision

- Validate whole files before loading; reject and quarantine on failure (moved to REJECTED_DIR, load marked failed in the audit table).
- File-level checks: parseable structure, expected columns, non-empty, exactly one (Year, Month) with valid ranges.
- Reporting month is derived from the Year and Month columns only. Filename is never trusted. FlightDate is not used (format ambiguity).
- Row-level problems (bad values, impossible dates, cross-column inconsistencies) load into bronze as-is and are handled in silver (dbt).

## Alternatives considered

- Filename as source of truth: rejected, not reliable.
- Majority month in the data: rejected, guesses intent.
- Declared month from the orchestrator or CLI: rejected for now, revisit when Airflow is added.
- Load everything with a status flag: rejected, wrong files would pollute bronze.

## Consequences

- A consistent file for the wrong month passes and loads as the month it contains. Accepted, since the content is the only truth available.
- One corrupt Month or Year cell rejects the whole file.
- Supersede logic keys on the derived month.
- Rejected files stay on disk for investigation and reprocessing.
