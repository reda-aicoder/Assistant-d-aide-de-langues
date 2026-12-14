#!/usr/bin/env bash
# Only on isolated fictitious Compose DB. Stop all other writes before running.
set -euo pipefail
[[ ${1:-} == --confirm-test-db ]] || { echo 'Dedicated fictitious DB: --confirm-test-db required.' >&2; exit 2; }
PY=${PYTHON_BIN:-.venv/bin/python}
mkdir -p preuves
proof() { local name=$1; shift; "$@" 2>&1 | tee "preuves/$name.txt"; }
proof config "$PY" -m scripts.check_db_config
proof migration-preservation-pg "$PY" -m scripts.proof_pg_migration --confirm-test-db
proof db-transactions "$PY" -m scripts.db_transactions --confirm-test-db
proof api-pg-simulated-console "$PY" -m scripts.proof_local --http --postgres-test --confirm-test-db --output preuves/api-pg-simulated.json
proof persistence-before "$PY" -m scripts.db_snapshot save --confirm-test-db
proof restart docker compose restart postgres
proof restart-health docker compose up -d --wait
proof persistence-after "$PY" -m scripts.db_snapshot compare --confirm-test-db
proof backup-restore bash scripts/backup_restore.sh --confirm-test-db
