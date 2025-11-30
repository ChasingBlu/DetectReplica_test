# ChasingBlu R&D Digital Laboratory — DetectReplica User Manual

Audience: operators, clerks, auditors. Goal: prevent duplicate benefit claims using serial numbers and full names only.

## Prerequisites
- Python 3.11/3.12 with dependencies installed: `pip install -r requirements.txt`.
- System OCR deps: Tesseract + Poppler. If Arabic model is not in the system path, set `TESSDATA_PREFIX` to a folder containing `ara.traineddata` (e.g., `data/tessdata`).
- Optional: virtualenv (`python -m venv .venv && .venv\Scripts\activate` on Windows).

## Setup
1) Install dependencies (see above).
2) Ensure a database path: defaults to `benefits.db` in the current directory. Override with env var `DETECTREPLICA_DB` (or full SQLAlchemy URL via `DETECTREPLICA_ENGINE_URL`).
3) (Optional) Set `DETECTREPLICA_REPORT_DIR` for where reports are written; defaults to cwd.

## PDF to CSV (voter roll extraction)
Command:
```
TESSDATA_PREFIX=path/to/tessdata python import_pdf.py <input.pdf> -o voters.csv --dpi 200 --first-page 1 --max-pages 5
```
- Remove `--max-pages` to process the entire file.
- Output CSV has two columns: `serial_no,full_name` (no headers).

### دليل سريع بالعربية (OCR)
- ثبّت Tesseract وأضف ملف اللغة العربية `ara.traineddata` (ضع المسار في المتغيّر `TESSDATA_PREFIX`).
- ثبّت Poppler لتشغيل `pdftoppm`.
- شغّل الأمر:
```
TESSDATA_PREFIX=مسار_اللغة python import_pdf.py data/input/ملف.pdf -o voters.csv --dpi 200
```
- الناتج ملف CSV بعمودين: الرقم التسلسلي، الاسم الكامل.

## CLI Commands (Typer)
All commands run from repo root (or wherever the DB should live).

- Load voters:
```
python app.py load voters.csv
```
Outputs number of citizens loaded. Duplicate serials within the CSV are skipped.

- Issue claim:
```
python app.py claim <serial> --clerk-id <id>
```
Returns `OK` or `DUPLICATE`. Exit code is 0 on success, non-zero on error.

- Daily duplicate report:
```
python app.py report YYYY-MM-DD -o duplicates_YYYY-MM-DD.csv
```
Writes a CSV of duplicate events for that date.

## GUI (PyQt5)
1) Run `python gui.py`.
2) Load tab: browse to `voters.csv` and click Load.
3) Claim tab: enter serial (and optional clerk ID), click Submit claim. Dialog shows `OK` or `DUPLICATE`.
4) Report tab: pick date, click Generate CSV. File path is shown in the dialog.

## Data Handling
- Stored data: serial_no (PK), full_name, claims, audit log events. No national IDs or addresses.
- Audit events: `bulk_load`, `claim_ok`, `duplicate_claim`, `report_generated`, each with timestamp and payload.

## Common Issues
- OCR language missing: install Arabic model or set `TESSDATA_PREFIX` to where `ara.traineddata` lives.
- Serial not found: ensure voters CSV was loaded into the current DB path.
- Duplicate errors during load: handled automatically by skipping repeated serials inside the same CSV.
- Permission/locking: ensure write access to the DB directory; close other processes using the DB.

## Operational Checks (daily)
1) Confirm DB path and writable directory.
2) Spot-check a few claims (one expected OK, one expected DUPLICATE).
3) Generate the daily duplicate report and archive it with date-based naming.
4) Back up `benefits.db` and report CSVs to the approved location.
