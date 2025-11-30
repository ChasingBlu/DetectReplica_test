from pathlib import Path

from sqlalchemy.orm import sessionmaker

from detectreplica import service
from detectreplica.db import Base, get_engine
from detectreplica.models import AuditLog, BenefitClaim, Citizen


def make_session():
    engine = get_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return Session


def test_load_and_claim_duplicate(tmp_path: Path):
    session_factory = make_session()
    csv_path = tmp_path / "voters.csv"
    csv_path.write_text("123,John Doe\n456,Jane Doe\n", encoding="utf-8")

    with session_factory() as session:
        service.load_citizens(csv_path, session)
        session.commit()

    with session_factory() as session:
        result_ok = service.claim_benefit("123", session, clerk_id="clerkA")
        assert result_ok == "OK"
        session.commit()

    with session_factory() as session:
        result_dup = service.claim_benefit("123", session, clerk_id="clerkA")
        assert result_dup == "DUPLICATE"
        session.commit()

    with session_factory() as session:
        claims = session.query(BenefitClaim).filter_by(serial_no=123).all()
        assert len(claims) == 1  # second claim should not be inserted
        dup_events = session.query(AuditLog).filter_by(event="duplicate_claim").all()
        assert len(dup_events) == 1


def test_normalize_serial_handles_arabic_digits():
    assert service.normalize_serial("١٢٣") == 123
    assert service.normalize_serial("  ٤٥٦ ") == 456
