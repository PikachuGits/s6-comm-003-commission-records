#!/usr/bin/env bash
# Single-command verification entry for ClawHunt #2287.
# Offline checks always run; PostgreSQL integration tests run only when
# TEST_DATABASE_URL points at the dedicated clawhunt_2287_test database.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

PYTHON="${PYTHON:-.venv/bin/python}"
"$PYTHON" scripts/offline_check.py

if [ -n "${TEST_DATABASE_URL:-}" ]; then
  "$PYTHON" -m pytest tests/ -q
else
  echo "TEST_DATABASE_URL not set; PostgreSQL integration tests skipped (offline schema checks passed)."
fi
