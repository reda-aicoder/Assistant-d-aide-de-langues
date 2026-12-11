# PostgreSQL 16 — migration, persistance, backup et restauration

**État : scripts préparés et syntaxe Bash vérifiée, pas de PostgreSQL/psycopg/Docker dans l'environnement de validation. Aucun dump ni restauration réel n'a été produit ici. PowerShell non exécuté.**

## Conditions de sécurité
Depuis `BACKEND_FINAL/backend/`, utiliser une nouvelle base exclusivement fictive ; arrêter tous les autres serveurs/clients avant la validation. Avec Docker Desktop/Engine démarré, réserver un projet Compose distinct (`anfer_m2_test`) et vérifier que 127.0.0.1:5433 n'est pas occupé par une autre DB. Le volume reste persistant ; ne jamais supprimer un volume existant pour résoudre un mot de passe. Le guard `scripts.check_db_config` exige une URL locale `postgresql+psycopg://...@localhost:5433/langues`, utilisateur langues, mot de passe correspondant et secret JWT valide. Ce guard ne prouve pas que les données sont fictives : la confirmation explicite reste obligatoire.

## Windows PowerShell (depuis backend)
```powershell
$env:COMPOSE_PROJECT_NAME='anfer_m2_test'
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.setup_local
powershell -ExecutionPolicy Bypass -File scripts/collect.ps1 -ConfirmTestDb
powershell -ExecutionPolicy Bypass -File scripts/validate_postgres.ps1 -ConfirmTestDb
```
## Linux (depuis backend)
```bash
export COMPOSE_PROJECT_NAME=anfer_m2_test
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.setup_local
bash scripts/collect.sh --confirm-test-db
bash scripts/validate_postgres.sh --confirm-test-db
```
`setup_local` ne doit pas être relancé si `.env` existe ; vérifier sa configuration en privé. Ne jamais transmettre les clés. Les scripts `collect` lancent la compilation, les tests ordinaires, Docker, Alembic et le seed deux fois. `validate_postgres` suppose que cette collecte a réussi.

## Contenu de la validation réelle à exécuter
1. `python -m scripts.check_db_config` : cohérence de la configuration locale, sans secrets.
2. `docker compose up -d --wait` ; `docker compose ps` ; `python -m alembic upgrade head` ; `python -m app.seed` deux fois ; `python -m scripts.db_proof`. Vérifie version 16, six tables métier + alembic_version, six PK, dix FK, deux uniques, les neuf index 0002 et les 12 scénarios (6 FR, 6 EN).
3. `python -m scripts.proof_pg_migration --confirm-test-db` : crée un schéma temporaire unique, applique 0001, crée des données fictives, applique 0002 et compare historique, recap, seed, index et métadonnées. Nettoie uniquement son schéma temporaire. Ne rétrograde pas le schéma public.
4. `python -m scripts.db_transactions --confirm-test-db` : CRUD, historique/recap JSON, contraintes email/code uniques, FK, PK composite et suppression interdite ; rollback intégral des fixtures de transaction.
5. `python -m scripts.proof_local --http --postgres-test --confirm-test-db --output preuves/api-pg-simulated.json` : parcours complet via Uvicorn et **PostgreSQL réel**, transport n8n simulé uniquement. Les comptes fictifs et le recap restent dans la base pour les étapes suivantes. Aucun appel externe.
6. `python -m scripts.db_snapshot save --confirm-test-db` ; `docker compose restart postgres` ; `docker compose up -d --wait` ; `python -m scripts.db_snapshot compare --confirm-test-db`. Compare comptages et empreintes de toutes les lignes ; ne partager que le résultat console, jamais le fichier d'empreintes.
7. `bash scripts/backup_restore.sh --confirm-test-db` ou `powershell -ExecutionPolicy Bypass -File scripts/backup_restore.ps1 -ConfirmTestDb`. La base doit contenir une session fictive terminée avec historique et recap.

## Commandes exécutées par le script de restauration
- `pg_dump -U langues -d langues -Fc -f <répertoire temporaire privé>/backup.dump` dans le conteneur.
- `createdb -U langues <nom temporaire unique>` puis `pg_restore -U langues --exit-on-error -d <base temporaire> <dump>`.
- Requêtes `psql -U langues -d ... -v ON_ERROR_STOP=1 -Atc ...` : 12 scénarios publics, comptage et empreinte agrégée de toutes les lignes pour users, classes, memberships, scenarios, assignments, sessions et alembic_version. Les contenus et empreintes ne sont pas affichés.
- Nettoyage de la seule base temporaire et du dump privé ; source conservée. Toute erreur ou différence doit arrêter la validation. Aucun `down -v` ni `dropdb langues`.

Les sorties se trouvent dans `backend/preuves/`. Si un échec survient, examiner la commande concernée et vérifier la base/source, ne pas falsifier les résultats. Le test ne constitue pas une politique de sauvegarde de production (rétention, chiffrement, copie hors site et restauration en environnement séparé à convenir).
