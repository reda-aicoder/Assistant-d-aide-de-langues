# Dedicated pilot DB, no production data. Restore into a NEW isolated database.
$ErrorActionPreference='Stop'
$name='langues_restore_'+(Get-Date -Format yyyyMMddHHmmss)
function Check { if ($LASTEXITCODE -ne 0) { throw 'Commande PostgreSQL échouée' } }
docker compose exec -T postgres pg_dump -U langues -d langues -Fc -f /tmp/m2-backup.dump; Check
docker compose exec -T postgres createdb -U langues $name; Check
docker compose exec -T postgres pg_restore -U langues --exit-on-error -d $name /tmp/m2-backup.dump; Check
docker compose exec -T postgres psql -U langues -d $name -v ON_ERROR_STOP=1 -c 'SELECT count(*) FROM scenarios;'; Check
docker compose exec -T postgres dropdb -U langues $name; Check
docker compose exec -T postgres rm -f /tmp/m2-backup.dump; Check
