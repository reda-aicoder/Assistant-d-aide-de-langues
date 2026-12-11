# Run in backend, with local .env and Docker Desktop. Dedicated test database only.
param([switch]$ConfirmTestDb)
$ErrorActionPreference = 'Stop'
if (-not $ConfirmTestDb) { throw 'Base fictive requise : relancer avec -ConfirmTestDb' }
$py = '.\.venv\Scripts\python.exe'
New-Item -ItemType Directory -Force preuves | Out-Null
function Run-Proof($name, [scriptblock]$cmd) {
    & $cmd 2>&1 | Tee-Object -FilePath "preuves/$name.txt"
    if ($LASTEXITCODE -ne 0) { throw "Echec : $name" }
}
Run-Proof config { & $py -m scripts.check_db_config }
Run-Proof compile { & $py -m compileall -q app tests scripts }
Run-Proof tests { & $py -m pytest -q -rs }
Run-Proof tests-agent { & $py -m pytest tests/agent -q -rs }
Run-Proof docker { docker compose up -d --wait }
Run-Proof docker-status { docker compose ps }
Run-Proof migration { & $py -m alembic upgrade head }
Run-Proof seed { & $py -m app.seed }
Run-Proof db { & $py -m scripts.db_proof }
Run-Proof seed-repeat { & $py -m app.seed }
Run-Proof db-repeat { & $py -m scripts.db_proof }
Write-Host 'Dans un autre terminal, démarrer Uvicorn puis exécuter :'
Write-Host '.\.venv\Scripts\python.exe -m scripts.proof_api --confirm-test-db'
