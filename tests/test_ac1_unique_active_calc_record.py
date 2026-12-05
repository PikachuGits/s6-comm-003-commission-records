from __future__ import annotations

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from tests.factories import calc_record


def test_ac1_duplicate_active_record_fails_and_voided_record_can_be_replaced(
    engine, clean_tables
):
    with Session(engine) as session:
        original = calc_record()
        session.add(original)
        session.commit()

        duplicate = calc_record()
        session.add(duplicate)
        with pytest.raises(IntegrityError):
            session.commit()
        session.rollback()

        original = session.get(type(original), original.id)
        original.status = "voided"
        original.voided_reason = "synthetic test replacement"
        session.commit()

        replacement = calc_record()
        session.add(replacement)
        session.commit()
        assert replacement.id is not None

        adjustment_one = calc_record(kind="adjustment")
        adjustment_two = calc_record(kind="adjustment")
        session.add_all([adjustment_one, adjustment_two])
        session.commit()
