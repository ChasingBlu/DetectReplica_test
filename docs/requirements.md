# ChasingBlu R&D Digital Laboratory — Requirements

## Functional
- Prevent duplicate benefit issuance using deterministic serial_no key.
- Offline operation; CLI (`app.py`) supports `load`, `claim`, `report`; GUI (`gui.py`) wraps same functions.
- OCR pipeline: `import_pdf.py` (pdf2image + pytesseract Arabic) -> CSV (`serial_no,full_name`) -> load into SQLite/Postgres.
- Duplicate rule: serial_no must exist in citizen table; first claim = OK, subsequent = DUPLICATE; audit every event.

## Non-Functional
- REPA pillars: Rigorous, Ethical, Precise, Accurate; data minimisation (serial+name only).
- Transparency: small codebase, audit_log for traceability; optional tamper-evident secure logging.
- Portability: Python 3.11/3.12; default SQLite; can point to Postgres via `DETECTREPLICA_ENGINE_URL`.
- Availability: local runtime, no network needed after install; backups of DB/report required.

## Interfaces
- CLI (Typer), GUI (PyQt5), DB (SQLAlchemy models), OCR entry (`import_pdf.py`), optional secure log via env.

## Constraints
- Tesseract with Arabic model required for OCR; Poppler required for PDF rendering.
- Serial_no treated as integer; malformed/non-numeric serials rejected on load/claim.

## Dependencies
- Python libs: see `requirements.txt`.
- System: Tesseract (with `ara.traineddata`), Poppler utilities.
