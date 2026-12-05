from __future__ import annotations

from uuid import UUID, uuid4

from app.models import CommCalcRecord, CommStatement

ORG_ID = UUID("00000000-0000-0000-0000-000000000101")
SITE_ID = UUID("00000000-0000-0000-0000-000000000102")
STAFF_ID = UUID("00000000-0000-0000-0000-000000000103")
PAYMENT_ID = UUID("00000000-0000-0000-0000-000000000104")


def calc_record(**overrides) -> CommCalcRecord:
    values = {
        "org_id": ORG_ID,
        "site_id": SITE_ID,
        "payment_id": PAYMENT_ID,
        "contract_id": uuid4(),
        "deal_id": uuid4(),
        "staff_id": STAFF_ID,
        "role": "owner",
        "kind": "accrual",
        "version_id": uuid4(),
        "rule_item_id": uuid4(),
        "base_cents": 125000,
        "gross_cents": 10000,
        "cap_reduced_cents": 0,
        "split_bp": 10000,
        "amount_cents": 10000,
        "trace": {"steps": [{"name": "fixture", "amount_cents": 10000}]},
        "input_hash": "a" * 64,
        "engine_version": "fixture-engine",
        "period": "2026-11",
        "status": "calculated",
        "source_event_id": uuid4(),
    }
    values.update(overrides)
    return CommCalcRecord(**values)


def statement(**overrides) -> CommStatement:
    values = {
        "org_id": ORG_ID,
        "site_id": SITE_ID,
        "staff_id": STAFF_ID,
        "period": "2026-11",
        "total_cents": 10000,
        "carry_over_cents": -500,
        "payable_cents": 9500,
        "record_count": 2,
        "status": "draft",
    }
    values.update(overrides)
    return CommStatement(**values)
