from sqlalchemy import BigInteger

from app.models import Base


MONEY_FIELDS = {
    "comm_calc_record": {
        "base_cents",
        "gross_cents",
        "cap_reduced_cents",
        "amount_cents",
    },
    "comm_statement": {"total_cents", "carry_over_cents", "payable_cents"},
}


def test_both_models_are_registered():
    assert set(Base.metadata.tables) == {"comm_calc_record", "comm_statement"}


def test_every_money_field_uses_big_integer():
    for table_name, columns in MONEY_FIELDS.items():
        table = Base.metadata.tables[table_name]
        for column_name in columns:
            assert isinstance(table.columns[column_name].type, BigInteger)


def test_calc_record_partial_unique_index_excludes_voided_and_adjustments():
    table = Base.metadata.tables["comm_calc_record"]
    index = next(
        item
        for item in table.indexes
        if item.name == "uq_comm_calc_record_active_payment_staff_role_kind"
    )
    assert index.unique is True
    assert [column.name for column in index.columns] == [
        "payment_id",
        "staff_id",
        "role",
        "kind",
    ]
    assert "status <> 'voided'" in str(index.dialect_options["postgresql"]["where"])
    assert "kind <> 'adjustment'" in str(index.dialect_options["postgresql"]["where"])
