#!/usr/bin/env python3
"""Database-free schema checks for the S6-COMM-003 deliverable.

This script proves the model metadata and migration text contain the contracted
structure without requiring PostgreSQL. Runtime behaviour (unique index and
locked-row triggers) is proven separately by the PostgreSQL integration tests.
"""
from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy import BigInteger

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.models import Base  # noqa: E402

EXPECTED_TABLES = {"comm_calc_record", "comm_statement"}
MONEY_FIELDS = {
    "comm_calc_record": (
        "base_cents",
        "gross_cents",
        "cap_reduced_cents",
        "amount_cents",
    ),
    "comm_statement": ("total_cents", "carry_over_cents", "payable_cents"),
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def main() -> None:
    tables = Base.metadata.tables
    if set(tables) != EXPECTED_TABLES:
        fail(f"tables are {sorted(tables)}, expected {sorted(EXPECTED_TABLES)}")

    for table_name, columns in MONEY_FIELDS.items():
        table = tables[table_name]
        for column_name in columns:
            if column_name not in table.c:
                fail(f"{table_name}.{column_name} is missing")
            if not isinstance(table.c[column_name].type, BigInteger):
                fail(f"{table_name}.{column_name} is not BigInteger")

    calc = tables["comm_calc_record"]
    index = next(
        (
            item
            for item in calc.indexes
            if item.name == "uq_comm_calc_record_active_payment_staff_role_kind"
        ),
        None,
    )
    if index is None:
        fail("partial unique index is missing from model metadata")
    if index.unique is not True:
        fail("partial unique index is not unique")
    if [column.name for column in index.columns] != [
        "payment_id",
        "staff_id",
        "role",
        "kind",
    ]:
        fail("partial unique index columns are not payment_id/staff_id/role/kind")
    predicate = str(index.dialect_options["postgresql"]["where"])
    for token in ("status <> 'voided'", "kind <> 'adjustment'"):
        if token not in predicate:
            fail(f"partial unique index predicate is missing: {token}")

    migration = (
        ROOT / "migrations" / "versions" / "0001_commission_records_and_statements.py"
    ).read_text(encoding="utf-8")
    required_migration_tokens = (
        "CREATE FUNCTION reject_locked_commission_update",
        "BEFORE UPDATE ON comm_calc_record",
        "BEFORE UPDATE ON comm_statement",
        "RAISE EXCEPTION 'locked records are immutable'",
        "ERRCODE = '55000'",
        'postgresql_where=sa.text("status <> \'voided\' AND kind <> \'adjustment\'")',
        "status IN ('pending', 'calculated', 'confirmed', 'locked', 'voided')",
        "status IN ('draft', 'sent', 'confirmed', 'disputed', 'approved', 'locked')",
        "role IN ('owner', 'assist')",
        "kind IN ('accrual', 'clawback', 'adjustment')",
        "period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'",
    )
    for token in required_migration_tokens:
        if token not in migration:
            fail(f"migration is missing: {token}")

    print("offline schema checks passed")
    print("- tables: comm_calc_record, comm_statement")
    print("- 7 money columns: BigInteger/BIGINT")
    print("- partial unique index: (payment_id, staff_id, role, kind) WHERE status <> 'voided' AND kind <> 'adjustment'")
    print("- locked-row BEFORE UPDATE triggers present for both tables")
    print("- status/role/kind/period checks present in migration")


if __name__ == "__main__":
    main()
