from __future__ import annotations

from sqlalchemy import BigInteger, CheckConstraint, DateTime, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class CommCalcRecord(Base):
    __tablename__ = "comm_calc_record"
    __table_args__ = (
        CheckConstraint("role IN ('owner', 'assist')", name="role_valid"),
        CheckConstraint(
            "kind IN ('accrual', 'clawback', 'adjustment')", name="kind_valid"
        ),
        CheckConstraint(
            "status IN ('pending', 'calculated', 'confirmed', 'locked', 'voided')",
            name="status_valid",
        ),
        CheckConstraint(
            "period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'", name="period_yyyy_mm"
        ),
        Index(
            "uq_comm_calc_record_active_payment_staff_role_kind",
            "payment_id",
            "staff_id",
            "role",
            "kind",
            unique=True,
            postgresql_where=text("status <> 'voided' AND kind <> 'adjustment'"),
        ),
    )

    id: Mapped[object] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    org_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)
    site_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)

    payment_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)
    contract_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)
    deal_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)
    staff_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    version_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)
    rule_item_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)

    base_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    gross_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    cap_reduced_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)
    split_bp: Mapped[int] = mapped_column(Integer, nullable=False)
    amount_cents: Mapped[int] = mapped_column(BigInteger, nullable=False)

    trace: Mapped[dict] = mapped_column(JSONB, nullable=False)
    input_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    engine_version: Mapped[str] = mapped_column(String(64), nullable=False)
    period: Mapped[str] = mapped_column(String(7), nullable=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, server_default=text("'pending'")
    )
    voided_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    supersedes_id: Mapped[object | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    source_event_id: Mapped[object] = mapped_column(UUID(as_uuid=True), nullable=False)

    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    created_by: Mapped[object | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    deleted_at: Mapped[object | None] = mapped_column(DateTime(timezone=True), nullable=True)
