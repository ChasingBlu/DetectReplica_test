# ChasingBlu R&D Digital Laboratory — DetectReplica Architecture

## Overview
- Typer CLI (`app.py`): commands `load`, `claim`, `report`.
- Service layer (`detectreplica/service.py`): CSV load with dedup, serial normalization (Arabic digits), duplicate detection, reporting.
- Data layer (`detectreplica/db.py`, `detectreplica/models.py`): SQLite with tables `citizen`, `benefit_claim`, `audit_log`; `init_db` creates schema; `session_scope` wraps transactions.
- OCR extractor (`import_pdf.py`): `pdf2image` -> `pytesseract -l ara` -> regex `^\s*([\d-]+)\s+(.+)$`; outputs CSV (`serial_no,full_name`).
- GUI (`gui.py`): PyQt5 wrapper over the same services (load CSV, submit claim, generate daily duplicate report).

## Data Flow
PDF -> `import_pdf.py` -> CSV -> `app.py load` -> SQLite (`citizen`).  
Claim -> `app.py claim` -> check `benefit_claim` for serial -> if duplicate, log `duplicate_claim`; else insert `benefit_claim` and log `claim_ok`.  
Report -> `app.py report` -> read `audit_log` duplicate events -> CSV report.

## Configuration
- `DETECTREPLICA_DB`: path to SQLite file (default `benefits.db` in cwd).
- `DETECTREPLICA_ENGINE_URL`: override full SQLAlchemy URL (e.g., Postgres).
- `DETECTREPLICA_REPORT_DIR`: output directory for reports (default cwd).
- `TESSDATA_PREFIX`: path to folder containing `ara.traineddata` for Tesseract.

## Responsibilities
| Component | Responsibility |
|-----------|----------------|
| `import_pdf.py` | Render PDF pages, OCR Arabic text, extract `serial,name` rows, emit CSV. |
| `app.py` (Typer) | User interface for load/claim/report; ensures DB init before actions. |
| `detectreplica/service.py` | Normalize serials, dedup CSV rows, enforce duplicate detection, write audit events, generate reports. |
| `detectreplica/db.py` | Engine/session management, schema creation helper. |
| `detectreplica/models.py` | ORM models: `citizen`, `benefit_claim`, `audit_log`. |
| `gui.py` | Minimal PyQt5 UI to call load/claim/report functions. |

## Diagram (text)
```
PDF -> import_pdf.py -> voters.csv -> app.py load -> SQLite (citizen)
                                      app.py claim -> benefit_claim + audit_log (claim_ok/duplicate_claim)
                                      app.py report -> CSV report from audit_log
GUI -> uses same service functions (load/claim/report)
```

## REPA Alignment
- Rigorous/Accurate: deterministic key (`serial_no`), duplicate logic unit-tested.
- Ethical: stores only serial+name; offline by default.
- Precise: explicit CLI/GUI flows; schema fixed.
- Logging: audit_log captures claims, duplicates, loads, reports for review.
