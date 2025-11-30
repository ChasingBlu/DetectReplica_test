from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from .db import Base


class Citizen(Base):
    __tablename__ = "citizen"

    serial_no = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)

    claims = relationship("BenefitClaim", back_populates="citizen")


class BenefitClaim(Base):
    __tablename__ = "benefit_claim"

    id = Column(Integer, primary_key=True, autoincrement=True)
    serial_no = Column(Integer, ForeignKey("citizen.serial_no"), nullable=False)
    ts = Column(DateTime, server_default=func.now(), nullable=False)
    clerk_id = Column(String, nullable=True)

    citizen = relationship("Citizen", back_populates="claims")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event = Column(String, nullable=False)
    actor_id = Column(String, nullable=True)
    payload = Column(Text, nullable=True)
    ts = Column(DateTime, server_default=func.now(), nullable=False)
