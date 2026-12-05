"""Create commission calculation records and monthly statements.

Revision ID: 0001_commission_records
Revises:
"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_commission_records"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "comm_calc_record",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("site_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("payment_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("contract_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("deal_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("staff_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("kind", sa.String(length=16), nullable=False),
        sa.Column("version_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("rule_item_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("base_cents", sa.BigInteger(), nullable=False),
        sa.Column("gross_cents", sa.BigInteger(), nullable=False),
        sa.Column("cap_reduced_cents", sa.BigInteger(), nullable=False),
        sa.Column("split_bp", sa.Integer(), nullable=False),
        sa.Column("amount_cents", sa.BigInteger(), nullable=False),
        sa.Column("trace", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("input_hash", sa.String(length=64), nullable=False),
        sa.Column("engine_version", sa.String(length=64), nullable=False),
        sa.Column("period", sa.String(length=7), nullable=False),
        sa.Column(
            "status",
            sa.String(length=16),
            server_default=sa.text("'pending'"),
            nullable=False,
        ),
        sa.Column("voided_reason", sa.Text(), nullable=True),
        sa.Column("supersedes_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("source_event_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("role IN ('owner', 'assist')", name="role_valid"),
        sa.CheckConstraint(
            "kind IN ('accrual', 'clawback', 'adjustment')",
            name="kind_valid",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'calculated', 'confirmed', 'locked', 'voided')",
            name="status_valid",
        ),
        sa.CheckConstraint(
            "period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'",
            name="period_yyyy_mm",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_comm_calc_record"),
    )
    op.create_index(
        "uq_comm_calc_record_active_payment_staff_role_kind",
        "comm_calc_record",
        ["payment_id", "staff_id", "role", "kind"],
        unique=True,
        postgresql_where=sa.text("status <> 'voided' AND kind <> 'adjustment'"),
    )

    op.create_table(
        "comm_statement",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("site_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("staff_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("period", sa.String(length=7), nullable=False),
        sa.Column("total_cents", sa.BigInteger(), nullable=False),
        sa.Column("carry_over_cents", sa.BigInteger(), nullable=False),
        sa.Column("payable_cents", sa.BigInteger(), nullable=False),
        sa.Column("record_count", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.String(length=16),
            server_default=sa.text("'draft'"),
            nullable=False,
        ),
        sa.Column("dispute_note", sa.Text(), nullable=True),
        sa.Column("auto_confirmed", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("locked_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('draft', 'sent', 'confirmed', 'disputed', 'approved', 'locked')",
            name="status_valid",
        ),
        sa.CheckConstraint(
            "period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'",
            name="period_yyyy_mm",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_comm_statement"),
    )

    op.execute(
        """
        CREATE FUNCTION reject_locked_commission_update()
        RETURNS trigger
        LANGUAGE plpgsql
        AS $$
        BEGIN
            IF OLD.status = 'locked' THEN
                RAISE EXCEPTION 'locked records are immutable'
                    USING ERRCODE = '55000';
            END IF;
            RETURN NEW;
        END;
        $$;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_comm_calc_record_reject_locked_update
        BEFORE UPDATE ON comm_calc_record
        FOR EACH ROW EXECUTE FUNCTION reject_locked_commission_update();
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_comm_statement_reject_locked_update
        BEFORE UPDATE ON comm_statement
        FOR EACH ROW EXECUTE FUNCTION reject_locked_commission_update();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_comm_statement_reject_locked_update ON comm_statement")
    op.execute("DROP TRIGGER IF EXISTS trg_comm_calc_record_reject_locked_update ON comm_calc_record")
    op.execute("DROP FUNCTION IF EXISTS reject_locked_commission_update()")
    op.drop_table("comm_statement")
    op.drop_index(
        "uq_comm_calc_record_active_payment_staff_role_kind",
        table_name="comm_calc_record",
    )
    op.drop_table("comm_calc_record")
