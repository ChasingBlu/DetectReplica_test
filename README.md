# ChasingBlu R&D Digital Laboratory — DetectReplica

Offline Python 3.11/3.12 tool to prevent duplicate disbursement of benefit vouchers. Stores only serial numbers and full names. Aligned with REPA pillars (Rigorous, Ethical, Precise, Accurate) and data minimisation.

## Setup
1) (Optional) virtualenv: `python -m venv .venv && .venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (Linux/macOS).
2) Install deps: `pip install -r requirements.txt`.
3) Install system OCR deps: Tesseract + Poppler (`apt install tesseract-ocr libtesseract-dev poppler-utils` on Ubuntu; Windows/macOS installers as appropriate). Ensure Arabic model `ara.traineddata` is available; set `TESSDATA_PREFIX` to its folder if not in the default location.

## CLI (Typer)
```
python app.py load voters.csv
python app.py claim <serial> --clerk-id <id>
python app.py report YYYY-MM-DD
```
`claim` prints `OK` or `DUPLICATE`; fatal errors exit non-zero.

## PDF to CSV (OCR)
```
TESSDATA_PREFIX=path/to/tessdata python import_pdf.py voters.pdf -o voters.csv [--dpi 300] [--first-page 1] [--max-pages N]
```
Uses pdf2image + Tesseract (Arabic) to extract `serial,full_name` rows. Remove `--max-pages` for full file.

## Minimal GUI (PyQt5)
```
python gui.py
```
Load CSV, submit claims, generate daily duplicate CSV.

## Tests
Run `python -m pytest` (uses in-memory SQLite).

## Database
Default SQLite file: `benefits.db` (override with `DETECTREPLICA_DB` or `DETECTREPLICA_ENGINE_URL`). Tables: `citizen`, `benefit_claim`, `audit_log`.
