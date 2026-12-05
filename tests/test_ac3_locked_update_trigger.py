from __future__ import annotations

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from tests.factories import calc_record, statement


def test_ac3_locked_calc_record_update_is_rejected(engine, clean_tables):
    with Session(engine) as session:
        locked = calc_record(status="locked")
        session.add(locked)
        session.commit()
        original_amount = locked.amount_cents

        with pytest.raises(DBAPIError, match="locked records are immutable"):
            session.execute(
                text("UPDATE comm_calc_record SET amount_cents = :amount WHERE id = :id"),
                {"amount": original_amount + 1, "id": locked.id},
            )
        session.rollback()

        persisted_amount = session.execute(
            text("SELECT amount_cents FROM comm_calc_record WHERE id = :id"),
            {"id": locked.id},
        ).scalar_one()
        assert persisted_amount == original_amount


def test_locked_monthly_statement_update_is_also_rejected(engine, clean_tables):
    with Session(engine) as session:
        locked = statement(status="locked")
        session.add(locked)
        session.commit()

        with pytest.raises(DBAPIError, match="locked records are immutable"):
            session.execute(
                text("UPDATE comm_statement SET payable_cents = payable_cents + 1 WHERE id = :id"),
                {"id": locked.id},
            )
        session.rollback()
