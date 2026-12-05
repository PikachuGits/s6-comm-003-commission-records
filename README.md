# ClawHunt #2287 — Commission records

This isolated deliverable creates the `comm_calc_record` and `comm_statement` PostgreSQL tables, SQLAlchemy 2 models, an Alembic migration, and focused constraint tests. It contains no client-identifying information and uses synthetic test data only.

## Scope

- `comm_calc_record`: calculation/accrual, clawback, and adjustment records, including JSONB trace data, the input hash, period, lifecycle status, and replacement reference.
- `comm_statement`: monthly totals, carry-over and payable amounts, statement status, confirmation data, and approver/locker references.
- Both tables include the common UUID identifiers and soft-delete/audit columns specified for business tables.
- This task does not implement a commission calculation engine, workflow, API, or foreign keys to tables owned by other tasks.

## Implementation notes

- Every monetary `*_cents` column is PostgreSQL `BIGINT`; `split_bp` and `record_count` are non-monetary integer values.
- The partial unique index on `comm_calc_record(payment_id, staff_id, role, kind)` applies where `status <> 'voided' AND kind <> 'adjustment'`. It implements the task's non-voided uniqueness rule while allowing replacement after voiding and multiple manual adjustments.
- A PostgreSQL `BEFORE UPDATE` trigger rejects updates when the old row has `status = 'locked'`. It is installed on both tables because each table has a locked state.
- The task does not define a uniqueness rule for monthly statements, a foreign-key target contract, or nullability for every source identifier. The models use UUID identifiers, require the listed calculation inputs, and deliberately add no cross-task foreign keys or extra statement uniqueness rule.
- `period` uses `YYYY-MM` text with a database check constraint; statuses and role/kind values are checked against the values in the task.
- Only synthetic UUIDs and sample amounts are used in tests.

## Requirements

Python 3.11 or newer and PostgreSQL 16. Dependencies are isolated in this task's virtual environment.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Set the database connection through the environment; do not commit credentials:

```bash
export DATABASE_URL='postgresql+psycopg://<role>@<host>:<port>/<database>'
.venv/bin/alembic upgrade head
```

To reverse this migration in a disposable development database:

```bash
.venv/bin/alembic downgrade base
```

## Tests

### Offline, database-free check (single command)

```bash
.venv/bin/python scripts/offline_check.py
```

It imports the SQLAlchemy models and reads the Alembic migration, then asserts the two tables, the seven `BigInteger` money columns, the partial unique index predicate, both `BEFORE UPDATE` locked-row triggers, and the status/role/kind/period checks. It needs no database and no network.

### PostgreSQL 16 integration tests

The integration tests migrate only a dedicated database named `clawhunt_2287_test`; the fixture refuses other database names and does not drop a schema. It truncates only the two task tables before each database test.

```bash
export TEST_DATABASE_URL='postgresql+psycopg://<role>@<host>:<port>/clawhunt_2287_test'
scripts/verify.sh            # offline check + PostgreSQL tests
# or: .venv/bin/python -m pytest tests/ -q
```

The suite covers:

| Acceptance criterion | Evidence |
|---|---|
| Duplicate non-voided accrual insert fails and insertion succeeds after voiding | `tests/test_ac1_unique_active_calc_record.py` |
| All monetary columns are `BIGINT` | `tests/test_ac2_money_columns_bigint.py`, `tests/test_models.py`; PostgreSQL catalog output is in `schema-proof.txt`, with a table screenshot in `schema-proof.png` (vector source: `schema-proof.svg`) |
| Updating a locked record is rejected | `tests/test_ac3_locked_update_trigger.py` (covers both tables) |

Without `TEST_DATABASE_URL`, the offline schema check still runs; PostgreSQL integration tests are skipped. A skipped integration test is not evidence of database execution.
