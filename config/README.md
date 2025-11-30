# ChasingBlu R&D Digital Laboratory — Configuration

Configuration options (via environment variables):

- `DETECTREPLICA_DB`: Path to SQLite DB file (default: `benefits.db` in current directory).
- `DETECTREPLICA_ENGINE_URL`: Full SQLAlchemy URL to override the engine (e.g., Postgres).
- `DETECTREPLICA_REPORT_DIR`: Directory to write reports (default: current directory).
- `TESSDATA_PREFIX`: Path to folder containing `ara.traineddata` for Tesseract OCR.
- `DETECTREPLICA_SECURE_LOG_DIR`: Optional path to write tamper-evident logs (SecureExperimentLogger).
- `DETECTREPLICA_SECURE_LOG_KEY`: Base64/hex/raw key (>=32 bytes) for secure logger.
- `DETECTREPLICA_SYSTEM_ID`: Optional identifier written into secure log entries (default: detectreplica).

Usage examples:
- Windows (PowerShell):  
  `$env:DETECTREPLICA_DB="C:\data\benefits.db"`
- Linux/macOS (bash):  
  `export DETECTREPLICA_DB=/opt/detectreplica/benefits.db`
