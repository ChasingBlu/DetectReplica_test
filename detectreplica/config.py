from pathlib import Path
import os

# Default location for the SQLite database.
DEFAULT_DB_PATH = Path(os.environ.get("DETECTREPLICA_DB", "benefits.db")).resolve()

# Database URL can be overridden (e.g., for tests or switching to Postgres).
DEFAULT_ENGINE_URL = os.environ.get(
    "DETECTREPLICA_ENGINE_URL", f"sqlite:///{DEFAULT_DB_PATH}"
)

# Directory where reports are written by default.
DEFAULT_REPORT_DIR = Path(os.environ.get("DETECTREPLICA_REPORT_DIR", ".")).resolve()
