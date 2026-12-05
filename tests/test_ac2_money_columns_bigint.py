from __future__ import annotations

from sqlalchemy import BigInteger, inspect

from tests.test_models import MONEY_FIELDS


def test_ac2_database_money_columns_are_bigint(engine, clean_tables):
    inspector = inspect(engine)
    for table_name, columns in MONEY_FIELDS.items():
        actual = {column["name"]: column for column in inspector.get_columns(table_name)}
        for column_name in columns:
            column = actual[column_name]
            assert isinstance(column["type"], BigInteger), (
                f"{table_name}.{column_name} expected BIGINT, got {column['type']}"
            )
