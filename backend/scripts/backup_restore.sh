#!/usr/bin/env bash
# Isolated synthetic Compose database only. Stop all writes before running.
set -euo pipefail
[[ ${1:-} == --confirm-test-db ]] || { echo 'Use --confirm-test-db; never run against real pupil data.' >&2; exit 2; }
PY=${PYTHON_BIN:-.venv/bin/python}
"$PY" -m scripts.check_db_config
name="langues_restore_$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
dir="/tmp/$name"
dump="$dir/backup.dump"
created=0
made_dir=0
pg() { docker compose exec -T postgres "$@"; }
cleanup() {
    local rc=0
    if (( created )); then pg dropdb -U langues "$name" || rc=1; fi
    if (( made_dir )); then pg rm -f "$dump" || rc=1; pg rmdir "$dir" || rc=1; fi
    return "$rc"
}
on_exit() {
    local status=$?
    trap - EXIT
    if ! cleanup; then echo 'Nettoyage incomplet : vérifier les objets temporaires de ce test.' >&2; exit 1; fi
    exit "$status"
}
trap on_exit EXIT
[[ $(pg psql -U langues -d langues -v ON_ERROR_STOP=1 -Atc 'SELECT count(*) FROM sessions WHERE ended_at IS NOT NULL AND recap IS NOT NULL AND json_array_length(history)>1;') -ge 1 ]] || { echo 'Exécuter d’abord le parcours API fictif PostgreSQL.' >&2; exit 2; }
pg mkdir -m 700 "$dir"; made_dir=1
pg pg_dump -U langues -d langues -Fc -f "$dump"
pg createdb -U langues "$name"; created=1
pg pg_restore -U langues --exit-on-error -d "$name" "$dump"
count_public() { pg psql -U langues -d "$1" -v ON_ERROR_STOP=1 -Atc 'SELECT count(*) FROM scenarios WHERE owner_id IS NULL;'; }
[[ $(count_public langues) == 12 && $(count_public "$name") == 12 ]]
for table in users classes memberships scenarios assignments sessions alembic_version; do
    before=$(pg psql -U langues -d langues -v ON_ERROR_STOP=1 -Atc "SELECT count(*) FROM $table;")
    after=$(pg psql -U langues -d "$name" -v ON_ERROR_STOP=1 -Atc "SELECT count(*) FROM $table;")
    [[ $before == "$after" ]]
    sql="SELECT md5(coalesce(string_agg(md5(to_jsonb(t)::text), '' ORDER BY md5(to_jsonb(t)::text)), '')) FROM $table t;"
    before_digest=$(pg psql -U langues -d langues -v ON_ERROR_STOP=1 -Atc "$sql")
    after_digest=$(pg psql -U langues -d "$name" -v ON_ERROR_STOP=1 -Atc "$sql")
    [[ $before_digest == "$after_digest" ]]
    echo "$table : $after lignes restaurées"
done
echo 'Restauration contrôlée : comptages et contenu identiques ; base source conservée.'
