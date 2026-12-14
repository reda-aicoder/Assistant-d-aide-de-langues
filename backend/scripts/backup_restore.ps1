param([switch]$ConfirmTestDb)
$ErrorActionPreference='Stop'
if (-not $ConfirmTestDb) { throw 'Base exclusivement fictive requise : relancer avec -ConfirmTestDb' }
$name='langues_restore_'+[guid]::NewGuid().ToString('N')
$dir="/tmp/$name"
$dump="$dir/backup.dump"
$created=$false
$madeDir=$false
function Check { if ($LASTEXITCODE -ne 0) { throw 'Commande PostgreSQL échouée' } }
& '.\.venv\Scripts\python.exe' -m scripts.check_db_config; Check
try {
    $n = docker compose exec -T postgres psql -U langues -d langues -v ON_ERROR_STOP=1 -Atc 'SELECT count(*) FROM sessions WHERE ended_at IS NOT NULL AND recap IS NOT NULL AND json_array_length(history)>1;'; Check
    if ([int]"$n" -lt 1) { throw 'Exécuter d’abord le parcours API fictif PostgreSQL.' }
    docker compose exec -T postgres mkdir -m 700 $dir; Check
    $madeDir=$true
    docker compose exec -T postgres pg_dump -U langues -d langues -Fc -f $dump; Check
    docker compose exec -T postgres createdb -U langues $name; Check
    $created=$true
    docker compose exec -T postgres pg_restore -U langues --exit-on-error -d $name $dump; Check
    $sql="SELECT count(*) FROM scenarios WHERE owner_id IS NULL;"
    $original = docker compose exec -T postgres psql -U langues -d langues -v ON_ERROR_STOP=1 -Atc $sql; Check
    $restored = docker compose exec -T postgres psql -U langues -d $name -v ON_ERROR_STOP=1 -Atc $sql; Check
    if ("$original".Trim() -ne '12' -or "$restored".Trim() -ne '12') { throw 'Nombre de scénarios inattendu' }
    foreach ($table in @('users','classes','memberships','scenarios','assignments','sessions','alembic_version')) {
        $sql="SELECT count(*) FROM $table;"
        $before=docker compose exec -T postgres psql -U langues -d langues -v ON_ERROR_STOP=1 -Atc $sql; Check
        $after=docker compose exec -T postgres psql -U langues -d $name -v ON_ERROR_STOP=1 -Atc $sql; Check
        if ("$before".Trim() -ne "$after".Trim()) { throw "Restauration différente : $table" }
        $sql="SELECT md5(coalesce(string_agg(md5(to_jsonb(t)::text), '' ORDER BY md5(to_jsonb(t)::text)), '')) FROM $table t;"
        $beforeDigest=docker compose exec -T postgres psql -U langues -d langues -v ON_ERROR_STOP=1 -Atc $sql; Check
        $afterDigest=docker compose exec -T postgres psql -U langues -d $name -v ON_ERROR_STOP=1 -Atc $sql; Check
        if ("$beforeDigest".Trim() -ne "$afterDigest".Trim()) { throw "Contenu différent : $table" }
        Write-Output "$table : $after lignes restaurées"
    }
    Write-Output 'Restauration vérifiée : 12 scénarios publics, comptages et contenu identiques. Base originale conservée.'
} finally {
    $cleanupFailed=$false
    if ($created) { docker compose exec -T postgres dropdb -U langues $name; if ($LASTEXITCODE -ne 0) { $cleanupFailed=$true } }
    if ($madeDir) {
        docker compose exec -T postgres rm -f $dump; if ($LASTEXITCODE -ne 0) { $cleanupFailed=$true }
        docker compose exec -T postgres rmdir $dir; if ($LASTEXITCODE -ne 0) { $cleanupFailed=$true }
    }
    if ($cleanupFailed) { throw 'Nettoyage incomplet : vérifier uniquement les objets temporaires de ce test.' }
}
