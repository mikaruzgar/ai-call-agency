import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    pass


class Client(Base):
    """
    Reserved for future use (admin dashboard, multi-tenant management).
    Not used by the call flow — client configs are loaded from YAML files.
    Not referenced by Call to avoid FK violations during YAML-driven onboarding.
    """
    __tablename__ = "clients"

    id: Mapped[str] = mapped_column(String, primary_key=True)  # matches YAML filename
    name: Mapped[str] = mapped_column(String, nullable=False)
    phone_number: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Call(Base):
    __tablename__ = "calls"
    # client_id is a plain string (YAML config key), not a FK.
    # Removing the FK prevents PostgreSQL violations when clients are
    # onboarded via YAML without a matching row in the clients table.
    __table_args__ = (
        Index("ix_calls_client_id", "client_id"),
        Index("ix_calls_started_at", "started_at"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    client_id: Mapped[str] = mapped_column(String, nullable=False)
    twilio_call_sid: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    caller_number: Mapped[str] = mapped_column(String, nullable=False)
    # active | completed | transferred | failed
    status: Mapped[str] = mapped_column(String, default="active")
    lead_captured: Mapped[bool] = mapped_column(Boolean, default=False)
    handoff_triggered: Mapped[bool] = mapped_column(Boolean, default=False)
    webhook_failed: Mapped[bool] = mapped_column(Boolean, default=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    turns: Mapped[list["Turn"]] = relationship(back_populates="call", order_by="Turn.turn_index")
    leads: Mapped[list["Lead"]] = relationship(back_populates="call")


class Turn(Base):
    __tablename__ = "turns"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    call_id: Mapped[str] = mapped_column(ForeignKey("calls.id"), nullable=False)
    turn_index: Mapped[int] = mapped_column(Integer, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)  # user | assistant
    text: Mapped[str] = mapped_column(Text, nullable=False)
    intent: Mapped[str | None] = mapped_column(String, nullable=True)
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    call: Mapped["Call"] = relationship(back_populates="turns")


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    call_id: Mapped[str] = mapped_column(ForeignKey("calls.id"), nullable=False)
    client_id: Mapped[str] = mapped_column(String, nullable=False)
    caller_phone: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    email: Mapped[str | None] = mapped_column(String, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    call: Mapped["Call"] = relationship(back_populates="leads")
