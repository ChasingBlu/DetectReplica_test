import csv
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable, Optional

from sqlalchemy import and_, select

from .config import DEFAULT_REPORT_DIR
from .models import AuditLog, BenefitClaim, Citizen
from .secure_log import get_secure_logger

DIGIT_TRANSLATION = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
LINE_PATTERN = re.compile(r"^\s*([\d\-]+)\s+(.+)$")


def normalize_serial(serial: str | int) -> int:
    """Normalize a serial number to an int, translating Arabic digits."""
    if isinstance(serial, int):
        return serial
    cleaned = str(serial).strip().translate(DIGIT_TRANSLATION)
    # Drop any leading/trailing non-digit characters.
    cleaned = re.sub(r"[^\d]", "", cleaned)
    if not cleaned:
        raise ValueError("Serial number is empty after normalization.")
    return int(cleaned)


def log_event(session, event: str, actor_id: Optional[str], payload: dict) -> None:
    session.add(
        AuditLog(
            event=event,
            actor_id=actor_id,
            payload=json.dumps(payload, ensure_ascii=False),
        )
    )
    # Optional tamper-evident logger if configured.
    try:
        secure_logger = get_secure_logger()
        if secure_logger:
            secure_logger.log_event(
                event=event,
                payload=payload,
                metadata={"actor_id": actor_id},
                severity="INFO",
            )
    except Exception:
        # Do not break primary logging on secure logger errors.
        pass


def load_citizens(csv_path: Path, session) -> int:
    """Bulk load citizens from a CSV with columns: serial_no, full_name."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {path}")
    loaded = 0
    skipped_duplicates = 0
    seen_serials: set[int] = set()
    with path.open("r", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        for row in reader:
            if len(row) < 2:
                continue
            serial_raw, name = row[0], row[1]
            try:
                serial_no = normalize_serial(serial_raw)
            except ValueError:
                continue
            full_name = name.strip()
            if not full_name:
                continue
            if serial_no in seen_serials:
                skipped_duplicates += 1
                continue
            seen_serials.add(serial_no)
            citizen = Citizen(serial_no=serial_no, full_name=full_name)
            session.merge(citizen)  # merge allows idempotent re-loads
            loaded += 1
    session.flush()
    log_event(
        session,
        event="bulk_load",
        actor_id=None,
        payload={
            "rows": loaded,
            "source": str(path),
            "skipped_duplicates": skipped_duplicates,
        },
    )
    return loaded


def claim_benefit(serial: str | int, session, clerk_id: Optional[str] = None) -> str:
    """Attempt to claim a benefit; returns 'OK' or 'DUPLICATE'."""
    serial_no = normalize_serial(serial)
    citizen = session.get(Citizen, serial_no)
    if not citizen:
        raise ValueError(f"Serial {serial_no} not found in citizen roll.")

    existing = session.execute(
        select(BenefitClaim).where(BenefitClaim.serial_no == serial_no)
    ).scalars().first()
    if existing:
        log_event(
            session,
            event="duplicate_claim",
            actor_id=clerk_id,
            payload={"serial_no": serial_no},
        )
        return "DUPLICATE"

    session.add(BenefitClaim(serial_no=serial_no, clerk_id=clerk_id))
    log_event(
        session,
        event="claim_ok",
        actor_id=clerk_id,
        payload={"serial_no": serial_no},
    )
    return "OK"


def generate_duplicate_report(
    date_str: str,
    session,
    output_dir: Path | None = None,
    filename: Optional[str] = None,
) -> Path:
    """Generate CSV of duplicate claims for a given YYYY-MM-DD date."""
    try:
        date = datetime.fromisoformat(date_str).date()
    except ValueError as exc:
        raise ValueError("Date must be in YYYY-MM-DD format.") from exc

    start = datetime.combine(date, datetime.min.time())
    end = start + timedelta(days=1)

    dup_events = session.execute(
        select(AuditLog)
        .where(
            and_(
                AuditLog.event == "duplicate_claim",
                AuditLog.ts >= start,
                AuditLog.ts < end,
            )
        )
        .order_by(AuditLog.ts)
    ).scalars().all()

    rows: list[tuple[int, str, str, Optional[str]]] = []
    for event in dup_events:
        payload = {}
        if event.payload:
            try:
                payload = json.loads(event.payload)
            except json.JSONDecodeError:
                payload = {}
        serial_no = payload.get("serial_no")
        citizen = session.get(Citizen, serial_no) if serial_no else None
        rows.append(
            (
                serial_no or "",
                citizen.full_name if citizen else "",
                event.ts.isoformat(sep=" ", timespec="seconds") if event.ts else "",
                event.actor_id or "",
            )
        )

    target = Path(output_dir) if output_dir else DEFAULT_REPORT_DIR
    if target.suffix:
        target.parent.mkdir(parents=True, exist_ok=True)
        out_path = target
    else:
        target.mkdir(parents=True, exist_ok=True)
        out_name = filename or f"duplicates_{date.isoformat()}.csv"
        out_path = target / out_name

    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["serial_no", "full_name", "event_ts", "clerk_id"])
        writer.writerows(rows)

    log_event(
        session,
        event="report_generated",
        actor_id=None,
        payload={"date": date.isoformat(), "rows": len(rows), "path": str(out_path)},
    )
    return out_path


def upsert_citizens(records: Iterable[tuple[int, str]], session) -> int:
    """Helper for tests or GUI to insert citizens from tuples."""
    inserted = 0
    for serial_no, full_name in records:
        try:
            normalized = normalize_serial(serial_no)
        except ValueError:
            continue
        if not full_name:
            continue
        session.merge(Citizen(serial_no=normalized, full_name=full_name.strip()))
        inserted += 1
    session.flush()
    return inserted
