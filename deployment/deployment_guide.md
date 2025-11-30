# ChasingBlu R&D Digital Laboratory — Deployment Guide

## Prerequisites
- Python 3.11/3.12.
- `pip install -r requirements.txt`.
- System OCR deps:
  - Windows: install Tesseract (ensure `tesseract.exe` on PATH or set `TESSDATA_PREFIX`); install Poppler (pdftoppm) and add to PATH.
  - Linux (Ubuntu): `sudo apt install tesseract-ocr libtesseract-dev poppler-utils`.
- Optional: virtualenv (`python -m venv .venv && .venv\Scripts\activate` on Windows).

## Environment Variables
- `DETECTREPLICA_DB`: path to SQLite DB (default `benefits.db` in working dir).
- `DETECTREPLICA_ENGINE_URL`: optional SQLAlchemy URL (e.g., Postgres).
- `DETECTREPLICA_REPORT_DIR`: where reports are written (default cwd).
- `TESSDATA_PREFIX`: path to folder containing `ara.traineddata` when using Arabic OCR.
- Optional tamper-evident logging: set `DETECTREPLICA_SECURE_LOG_DIR` and `DETECTREPLICA_SECURE_LOG_KEY` (>=32-byte key, base64/hex/raw) to emit chained encrypted logs alongside DB audit entries.

## Steps
1) Obtain code (clone/unpack).
2) (Optional) Create/activate venv.
3) Install deps: `pip install -r requirements.txt`.
4) Verify tests: `python -m pytest`.
5) OCR extraction:  
   `TESSDATA_PREFIX=path/to/tessdata python import_pdf.py data/input/your.pdf -o voters.csv --dpi 200`  
   (add `--first-page/--max-pages` for a smoke sample; remove to process all).
6) Load voters into DB:  
   `python app.py load voters.csv`
7) Issue claim:  
   `python app.py claim <serial> --clerk-id <id>` (expect `OK` or `DUPLICATE`).
8) Generate daily duplicate report:  
   `python app.py report YYYY-MM-DD -o duplicates_YYYY-MM-DD.csv`
9) Optional GUI:  
   `python gui.py` (load CSV, submit claim, generate report).

## Offline Note
Runtime requires no network once dependencies and OCR data are installed.

## Files/Paths
- Default DB: `benefits.db` in current working directory unless overridden.
- Inputs: `data/input/`, outputs/reports: `data/output/` (or `DETECTREPLICA_REPORT_DIR`).
