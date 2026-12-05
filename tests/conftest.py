from __future__ import annotations

import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, make_url

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def engine() -> Engine:
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("PostgreSQL integration tests require TEST_DATABASE_URL")

    url = make_url(database_url)
    if url.database != "clawhunt_2287_test":
        pytest.fail(
            "Refusing to migrate: TEST_DATABASE_URL must target the dedicated "
            "clawhunt_2287_test database"
        )

    test_engine = create_engine(database_url, pool_pre_ping=True)
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    try:
        with test_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        command.upgrade(config, "head")
    except Exception:
        test_engine.dispose()
        raise

    yield test_engine
    test_engine.dispose()


@pytest.fixture
def clean_tables(engine: Engine) -> None:
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE TABLE comm_statement, comm_calc_record"))
