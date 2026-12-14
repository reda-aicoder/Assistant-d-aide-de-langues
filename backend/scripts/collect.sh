#!/usr/bin/env bash
# Dedicated fictitious database only; run from backend/.
set -euo pipefail
[[ ${1:-} == --confirm-test-db ]] || { echo 'Use --confirm-test-db on a dedicated fictitious database.' >&2; exit 2; }
PY=${PYTHON_BIN:-.venv/bin/python}
mkdir -p preuves
proof() { local name=$1; shift; "$@" 2>&1 | tee "preuves/$name.txt"; }
proof config "$PY" -m scripts.check_db_config
proof compile "$PY" -m compileall -q app tests scripts
proof tests "$PY" -m pytest -q -rs
proof tests-agent "$PY" -m pytest tests/agent -q -rs
proof docker docker compose up -d --wait
proof docker-status docker compose ps
proof migration "$PY" -m alembic upgrade head
proof seed "$PY" -m app.seed
proof db "$PY" -m scripts.db_proof
proof seed-repeat "$PY" -m app.seed
proof db-repeat "$PY" -m scripts.db_proof
