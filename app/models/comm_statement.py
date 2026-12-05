from __future__ import annotations

from sqlalchemy import BigInteger, CheckConstraint, DateTime, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class CommStatement(Base):
    __tablename__ = "comm_statement"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'sent', 'confirmed', 'disputed', 'approved', 'locked')",
            name="status_valid",
        ),
        CheckConstraint(
            "period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'", name="period_yyyy_mm"
        ),
    )

    id: Mapped[object] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    org_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)
    site_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)

    staff_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)
    period: Mapped[str] = mapped_column(String(7), nullable=False)
    total_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    carry_over_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    payable_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    record_count: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, server_default=text("'draft'")
    )
    dispute_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    auto_confirmed: Mapped[bool] = mapped_column(
        nullable=False, server_default=text("false")
    )
    confirmed_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_by: Mapped[object | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    locked_by: Mapped[object | None] = mapped_column(UUID(as_uuid=True), nullable=True)

    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    created_by: Mapped[object | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    deleted_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
