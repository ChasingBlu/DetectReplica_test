# ChasingBlu R&D Digital Laboratory — DetectReplica Test Schema (REPA-aligned)

## Objectives
- Verify duplicate-prevention pipeline end-to-end (OCR → CSV → DB load → claim logic → reporting).
- Uphold REPA pillars: Rigorous (repeatable steps), Ethical (PII minimisation), Precise (deterministic serial key), Accurate (no false inserts; deterministic duplicate detection).

## Scope
- OCR extractor: `import_pdf.py` (pdf2image + pytesseract).
- Data load + database: `detectreplica.service.load_citizens` via `app.py load`.
- Claim path + duplicate handling: `app.py claim` / `service.claim_benefit`.
- Reporting: `app.py report` / `service.generate_duplicate_report`.
- UI smoke: `gui.py` launches and runs the three functions.

## Environment
- Python 3.11/3.12 with deps from `requirements.txt`.
- SQLite (default) at `benefits.db` or override via `DETECTREPLICA_DB` / `DETECTREPLICA_ENGINE_URL`.
- OCR: Poppler + Tesseract with Arabic model. If `ara.traineddata` is not in the system directory, set `TESSDATA_PREFIX` to a folder containing it (e.g., `data/tessdata`).
- Sample input: `data/input/??? ???.pdf` (~974 KB, 165 pages).

## Data Handling (REPA/ISO cues)
- PII minimised: serial + full name only; no ID numbers retained.
- Test data kept under `data/output/` with date-stamped filenames.
- Logs: audit events written to `audit_log` table; REPA-compliant timestamping baked into DB rows.

## Test Cases
1) **Unit sanity (in-memory DB)**  
   - Command: `python -m pytest`  
   - Expect: all tests pass (`tests/test_app.py`).

2) **OCR extraction smoke (limited pages)**
   - Pre: ensure `TESSDATA_PREFIX` points to folder with `ara.traineddata`.
   - Command: `python import_pdf.py data/input/??? ???.pdf -o data/output/voters_small_sample.csv --dpi 200 --first-page 1 --max-pages 5`
     - On Windows the short filename `data/input/A181~1.PDF` avoids Unicode path issues.
   - Expect: CSV generated with serial,name rows; note OCR noise if present.

3) **Bulk load (idempotent, duplicate-skip)**  
   - Env: `DETECTREPLICA_DB=data/output/benefits_test.db`.  
   - Command: `python app.py load data/output/voters_small_sample.csv`  
   - Expect: load count equals unique serials; duplicates in the same CSV are skipped, not errors.

4) **Claim OK + Duplicate path**  
   - Commands:  
     - `python app.py claim <serial> --clerk-id tester` (expect `OK`).  
     - Repeat same serial (expect `DUPLICATE`, and only one row in `benefit_claim`).

5) **Daily duplicate report**  
   - Command: `python app.py report YYYY-MM-DD -o data/output/duplicates_YYYY-MM-DD.csv`  
   - Expect: CSV exists with headers and duplicate events for that date; audit_log row with `report_generated`.

6) **GUI smoke**  
   - Command: `python gui.py`  
   - Steps: open app, load CSV, submit claim, run report.  
   - Expect: no crashes; messages align with CLI results.

## Sign-off
- Tester: __________  Date/Time (UTC+2): __________
- Notes/defects: __________________________________
