# Only on isolated fictitious Compose DB. Stop all other writes before running.
param([switch]$ConfirmTestDb)
$ErrorActionPreference='Stop'
if (-not $ConfirmTestDb) { throw 'Base fictive dédiée requise : -ConfirmTestDb' }
$py = '.\.venv\Scripts\python.exe'
New-Item -ItemType Directory -Force preuves | Out-Null
function Run-Proof($name,[scriptblock]$cmd) {
    & $cmd 2>&1 | Tee-Object -FilePath "preuves/$name.txt"
    if ($LASTEXITCODE -ne 0) { throw "Echec : $name" }
}
Run-Proof config { & $py -m scripts.check_db_config }
Run-Proof migration-preservation-pg { & $py -m scripts.proof_pg_migration --confirm-test-db }
Run-Proof db-transactions { & $py -m scripts.db_transactions --confirm-test-db }
Run-Proof api-pg-simulated-console { & $py -m scripts.proof_local --http --postgres-test --confirm-test-db --output preuves/api-pg-simulated.json }
Run-Proof persistence-before { & $py -m scripts.db_snapshot save --confirm-test-db }
Run-Proof restart { docker compose restart postgres }
Run-Proof restart-health { docker compose up -d --wait }
Run-Proof persistence-after { & $py -m scripts.db_snapshot compare --confirm-test-db }
Run-Proof backup-restore { powershell -ExecutionPolicy Bypass -File scripts/backup_restore.ps1 -ConfirmTestDb }
