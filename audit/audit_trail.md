# ChasingBlu R&D Digital Laboratory — Audit Trail

## What is Logged
- `bulk_load`: CSV load events (rows loaded, source path, skipped duplicates).
- `claim_ok`: successful claims (serial_no, clerk_id).
- `duplicate_claim`: duplicate attempts (serial_no, clerk_id).
- `report_generated`: duplicate report creation (date, rows, path).

## Fields (audit_log table)
- `id` (auto), `event` (string), `actor_id` (optional), `payload` (JSON string), `ts` (timestamp).

## How to Review
- SQLAlchemy/SQLite example queries:
  - `select * from audit_log order by ts desc limit 50;`
  - `select * from audit_log where event='duplicate_claim' and date(ts)='YYYY-MM-DD';`
- Generated CSV reports: `app.py report YYYY-MM-DD -o path.csv` reads duplicate_claim events for that date.

## Retention & REPA Notes
- Keep audit_log and reports immutable; back up DB and report CSVs daily.
- REPA requires truthful, complete logging; if an action cannot be logged, treat it as suspicious and escalate.
- Suggested review cadence: daily for duplicates; weekly summary of load/report events.
