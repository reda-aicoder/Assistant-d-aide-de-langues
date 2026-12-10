# Run in backend, with local .env and Docker Desktop. Dedicated test database only.
$ErrorActionPreference = 'Stop'
$py = '.\.venv\Scripts\python.exe'
New-Item -ItemType Directory -Force preuves | Out-Null
function Run-Proof($name, [scriptblock]$cmd) {
    & $cmd 2>&1 | Tee-Object -FilePath "preuves/$name.txt"
    if ($LASTEXITCODE -ne 0) { throw "Echec : $name" }
}
Run-Proof compile { & $py -m compileall -q app scripts }
Run-Proof tests { & $py -m pytest -q -rs }
Run-Proof docker { docker compose up -d --wait }
Run-Proof docker-status { docker compose ps }
Run-Proof migration { & $py -m alembic upgrade head }
Run-Proof seed { & $py -m app.seed }
Run-Proof db { & $py -m scripts.db_proof }
Write-Host 'Dans un autre terminal, démarrer Uvicorn puis exécuter :'
Write-Host '.\.venv\Scripts\python.exe -m scripts.proof_api --confirm-test-db'
