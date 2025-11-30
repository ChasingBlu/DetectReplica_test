# ChasingBlu R&D Digital Laboratory — Threat Model

## Assets
- `benefits.db` (citizen roster, benefit_claim, audit_log).
- OCR outputs (voters CSV).
- Duplicate reports (CSV).
- Application code and configs.

## Entry Points
- CLI (`app.py`).
- GUI (`gui.py`).
- Local filesystem (CSV/PDF inputs, DB/report outputs).

## Threats
- Tampering with DB (modifying claims/audit logs).
- Malicious or corrupted CSV/PDF input.
- OCR misreads leading to wrong serials.
- Deletion or loss of audit logs/reports.
- Unauthorized access to machine/DB.

## Controls
- Offline by default; minimal data stored (serial+name).
- Deterministic key (serial_no) and duplicate check with audit logging.
- `audit_log` records load/claim/report events.
- File permissions: run under least privilege; restrict DB/report directories.
- Backup/restore procedures for DB and reports.
- Optional: checksums/signatures for DB/report backups if integrity is required.

## Residual Risks
- OCR accuracy errors on low-quality scans.
- Local machine compromise bypasses app-level controls.
- Manual processes (backups/reviews) must be followed to maintain assurance.
