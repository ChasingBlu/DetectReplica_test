# ChasingBlu R&D Digital Laboratory — Operator / IT Training Checklist

## Install & Configure
- Install Python 3.11/3.12 and `pip install -r requirements.txt`.
- Install Tesseract + Poppler; ensure `tesseract` and `pdftoppm` are on PATH.
- Place `ara.traineddata` locally; set `TESSDATA_PREFIX` to its folder if not in the system location.
- Set env vars as needed: `DETECTREPLICA_DB` (DB path), `DETECTREPLICA_REPORT_DIR` (reports), optional `DETECTREPLICA_ENGINE_URL`.

## Smoke Test
- OCR sample: `TESSDATA_PREFIX=... python import_pdf.py data/input/your.pdf -o data/output/voters_sample.csv --first-page 1 --max-pages 5`.
- Load: `python app.py load data/output/voters_sample.csv`.
- Claim: `python app.py claim <serial> --clerk-id test` → expect `OK`; repeat same serial → `DUPLICATE`.
- Report: `python app.py report YYYY-MM-DD -o data/output/duplicates_test.csv`.

## Operations
- Full OCR run (remove `--max-pages`) → produce `voters.csv`.
- Load full CSV, then process claims via CLI or GUI.
- Daily: generate duplicate report, archive DB/report; verify write permissions.

## Backup/Restore
- Backup `benefits.db` and report CSVs to approved location.
- To restore: replace DB file, rerun a claim/report smoke test.

## Escalation / Troubleshooting
- OCR language error: confirm `TESSDATA_PREFIX` and `ara.traineddata`.
- Serial not found: ensure correct DB path and CSV loaded.
- Permissions: run from a writable directory; avoid concurrent DB access.
