# Projet 9 — Backend M2 Anfer, révision de validation du handoff du 11/12/2026

**Commencer par [BACKEND_FINAL_REPORT.md](../BACKEND_FINAL_REPORT.md)** et [le guide Omar](../docs/INTEGRATION_OMAR.md). Les documents V2/V3/V4 sont historiques. Le module IA final d'Anass et ses tests sont conservés à l'identique. La version locale est validée sous Linux avec SQLite et transport fournisseur simulé ; PostgreSQL 16, n8n/Gemini live, restauration, environnement partagé et PR distante ne sont pas validés.

## Prérequis
Python 3.11+ (tests de cette livraison exécutés en Python 3.13.5), Docker Desktop/Engine avec Compose, Git, accès n8n autorisé et clé Gemini du projet. Utiliser exclusivement une base de test et des comptes fictifs. Ne jamais partager `.env`.

### Windows PowerShell — depuis `backend/`
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.setup_local
```
### Linux — depuis `backend/`
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.setup_local
```
Le script génère les secrets JWT/DB et demande la clé Gemini sans l'afficher. Il refuse d'écraser un `.env` existant. Compléter en privé `N8N_WEBHOOK_URL`, éventuellement les deux variables d'en-tête n8n, et les variables modèles approuvées. Configuration opérationnelle : `LLM_PROVIDER=n8n`, `LLM_FALLBACK_PROVIDER=gemini`. Les timeouts et prix de référence sont ceux du handoff final. Ne pas utiliser un webhook tiers sans accord. Ne jamais désactiver TLS.

## 1. PostgreSQL 16, migrations, seed et tests
Démarrer Docker. Sur Windows :
```powershell
powershell -ExecutionPolicy Bypass -File scripts/collect.ps1 -ConfirmTestDb
```
Sous Linux :
```bash
bash scripts/collect.sh --confirm-test-db
```
Ces scripts exécutent compilation, tests globaux/IA, Compose, migration Alembic jusqu'à `0002`, seed deux fois et contrôle PostgreSQL 16. Les fichiers sont écrits dans `backend/preuves/`. Ensuite, après arrêt de toute autre écriture, exécuter `scripts/validate_postgres.ps1 -ConfirmTestDb` (Windows) ou `bash scripts/validate_postgres.sh --confirm-test-db` (Linux) pour la migration préservant les données en schéma isolé, CRUD/contraintes, parcours PostgreSQL avec transport IA simulé, redémarrage et restauration. Voir `../docs/BACKUP_RESTORE_GUIDE.md`. Aucun de ces contrôles PostgreSQL ne remplace l'exécution réelle. Le port DB est lié à 127.0.0.1. Ne pas supprimer un ancien volume pour résoudre une erreur d'authentification. En cas de base existante, sauvegarder et synchroniser le mot de passe SQL via un opérateur autorisé.

## 2. Serveur et contrat API
Windows :
```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-proxy-headers --log-config scripts/logging.json
```
Linux :
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-proxy-headers --log-config scripts/logging.json
```
- API locale : `http://127.0.0.1:8000/api/v1`.
- Health : `GET /api/v1/health` → `{"status":"ok"}` ; ne prouve pas DB/IA.
- Swagger : `http://127.0.0.1:8000/docs`.
- OpenAPI : `http://127.0.0.1:8000/openapi.json` et `../docs/openapi.json`.
- Pour vérifier le contrat : `python -m scripts.verify_contract` (DB/driver configurés).
- `CORS_ORIGINS` doit contenir les origines exactes communiquées par Omar. Pour un environnement partagé, faire approuver l'URL HTTPS, les règles réseau et le reverse proxy. Localhost n'est pas accessible depuis une autre machine.

## 3. Preuves live séparées : n8n puis Gemini
Sur une DB dédiée, exécuter d'abord `python -m app.agent.provider_check`, puis `python -m app.agent.n8n_tls_check` après autorisation du propriétaire. Le contrôle TLS seul ne teste pas les quatre fonctions. Pour les preuves isolées, régler **dans les deux terminaux** (serveur et client) les mêmes variables de sélection, sans changer les secrets :
```powershell
$env:LLM_PROVIDER='n8n'
$env:LLM_FALLBACK_PROVIDER=''
```
Sous Linux : `export LLM_PROVIDER=n8n LLM_FALLBACK_PROVIDER=''`.
Redémarrer le serveur avec la commande ci-dessus, puis dans le terminal client :
```powershell
.\.venv\Scripts\python.exe -m scripts.proof_api --confirm-test-db --provider n8n --output preuves/api-n8n.json
```
Linux : remplacer `.\.venv\Scripts\python.exe` par `python` dans l'environnement virtuel.
Recommencer avec `LLM_PROVIDER=gemini`, fallback vide, redémarrer Uvicorn et exécuter :
```powershell
.\.venv\Scripts\python.exe -m scripts.proof_api --confirm-test-db --provider gemini --output preuves/api-gemini.json
```
Le script écrit les requêtes/réponses expurgées, les statuts et un PDF fictif si export réussi. Capturer des logs distincts et propres par fournisseur, puis utiliser `python -m scripts.verify_live_logs --provider n8n --proof preuves/api-n8n.json --log preuves/n8n-server.log --output preuves/metrics-n8n.json` (idem gemini). Le script exige quatre métriques de succès concordantes et refuse le mode simulé ; si le fournisseur effectue plusieurs appels réussis internes, vérifier manuellement plutôt que déclarer une réussite automatique. Voir le guide Frontend. Vérifier dans les logs de FastAPI le fournisseur réel pour chacune des quatre fonctions. La traduction utilise `rapidement` (pas une traduction du glossaire local). Les scénarios et textes sont fictifs. Les journaux de l'adaptateur direct hors FastAPI restent sous la responsabilité d'Anass : ne jamais partager de texte d'erreur brut. Restaurer ensuite `LLM_PROVIDER=n8n`, `LLM_FALLBACK_PROVIDER=gemini` et redémarrer. `python -m pytest tests/agent -m live -v` est complémentaire, requiert accès autorisé ; le test de traduction restaurant hérité peut utiliser le glossaire local. Ne pas épuiser de quotas réels pour simuler des incidents.

## 4. Régression locale reproductible (sans services externes)
```bash
python -m compileall -q app tests scripts
python -m pytest -q -rs
python -m pytest tests/agent -q -rs
python -m pytest tests/test_backend.py -k 'provider_failure or api_n8n_fallback' -v
python -m scripts.proof_local --http --output preuves/api-local.json
```
`proof_local` crée une SQLite temporaire et des comptes fictifs. Uvicorn répond réellement sur loopback ; l'agent et le parser n8n sont ceux du handoff, mais le transport externe est simulé. Il n'envoie aucun prompt au réseau externe. Le fichier JSON et le PDF sont produits par l'API. Ces résultats ne sont pas des preuves live de PostgreSQL ou des fournisseurs.

## 5. Backup/restore réel
Arrêter les écritures (serveur et autres clients). Exécuter seulement sur la DB fictive Compose :
```powershell
powershell -ExecutionPolicy Bypass -File scripts/backup_restore.ps1 -ConfirmTestDb 2>&1 | Tee-Object preuves/backup-restore.txt
```
Sous Linux : `bash scripts/backup_restore.sh --confirm-test-db 2>&1 | tee preuves/backup-restore.txt` avec `set -o pipefail`. La restauration utilise une nouvelle DB temporaire puis la supprime, pas la DB originale. Le script compare les comptages et le contenu complet des lignes par empreinte agrégée, sans afficher les données ni les empreintes. Il exige une session fictive terminée. Ce n’est pas une certification de sauvegarde de production.

## 6. Sécurité et décisions
Inscription publique réservée aux étudiants. Provisionnement enseignant via `python -m app.provision_teacher`, audit via `python -m app.audit_teachers` et rotation codes via `python -m app.rotate_join_codes`, sous autorisation et sur DB appropriée. Examiner les options `--help` avant toute action. Ne pas révoquer de vrais comptes automatiquement. Code classe masqué aux élèves, 16 hex, gestion collision. Limites proposées : aide 10/min, traduction 15/min par utilisateur ; pilote mono-processus seulement. Les tokens n8n non remontés sont ambigus : logs Backend `unknown_or_zero` pour les zéros, ne pas les traiter comme une consommation certaine. Les droits, CORS, politique de rétention/consentement, mécanisme de provisionnement, changement du join_code, seuils IA et arabe hors MVP sont à valider avec l'équipe. Pas de déploiement public sans HTTPS et revue de sécurité.

## 7. Git
Branche d'intégration locale : `feature/anfer-m2-validation`, créée depuis le bundle de la dernière intégration (`4e9d792`). Elle n'est pas le dépôt partagé. Voir `PROOFS/git-final.txt` dans le pack de livraison pour le SHA de base et le SHA final. Vérifier le dépôt réel, sauvegarder les changements, relire le diff, vérifier que `.env`, dumps et preuves brutes restent ignorés. Fusionner sous contrôle d'Anass et Reda. Pousser seulement vers le dépôt autorisé ; ouvrir la PR vers `dev` après confirmation de Reda. Aucune PR distante n'a été créée ici.

Pour les preuves de cette révision : `PROOFS/` à la racine de la livraison, 135 tests locaux réussis, 4 live ignorés ; 36 requêtes Uvicorn sur SQLite et transport IA simulé. Le port hôte PostgreSQL attendu par le template est 5433. Voir `../docs/SECURITY_REPORT.md` et `../docs/GITHUB_HANDOFF.md`.


## Note de livraison à Omar
Le ZIP est un snapshot de sources, pas un clone Git : aucun `.git`, `.env` privé ni bundle Git n'est inclus. Créer votre environnement local avec `python -m scripts.setup_local` après installation des dépendances. Le générateur configure le port Compose hôte `5433`. Avant le premier démarrage, vérifier que `DATABASE_URL` et `POSTGRES_PASSWORD` concordent avec le service Compose.
