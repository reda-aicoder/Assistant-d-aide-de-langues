# Rapport final de validation Backend M2 — Projet 9

**Responsable : Anfer — 11 décembre 2026. Statut : candidat d'intégration locale, validation externe encore bloquée.**

## 1. Audit et provenance
Le ZIP `Anfer_Backend_M2_FINAL_HANDOFF.zip` a été ouvert et vérifié, et son code correspond au commit local `4e9d792519e96cc044f2e30891a9651b78e42a36` du bundle précédent. Le rapport précédent a été relu et le PDF pédagogique fourni a été extrait et rendu : 1 élève, 1 session, 1 erreur G_CONJ. L'architecture FastAPI/SQLAlchemy/Alembic, les six modèles métier et les 24 opérations du contrat ont été conservés. La V4 et le snapshot V2 n'ont pas été utilisés comme nouvelles bases. La nouvelle branche locale est `feature/anfer-m2-validation`. Aucun accès au véritable dépôt `dev` n'a été obtenu.

Première exécution de cette révision : **127 passed, 4 skipped**. L'audit a trouvé des contrôles PostgreSQL limités à un seul index, une restauration vérifiant seulement les comptages, pas de contrôle de persistance après redémarrage, une différence temporelle de login pour comptes inconnus, des en-têtes CORS non exposés au navigateur, un exemple de date de devoir figé et une expurgation limitée aux clés JSON. Les preuves PostgreSQL réelles et fournisseurs restaient absentes.

## 2. Corrections réalisées
- `backend/app/main.py` : normalisation des origines CORS et exposition des en-têtes Retry-After / Content-Disposition ; calcul scrypt même pour un compte inconnu, sans changer la réponse 401, le JWT ou les routes.
- `scripts/db_proof.py` vérifie désormais les six PK, dix FK, deux contraintes uniques et neuf index de 0002, version PostgreSQL 16 et seed. `check_db_config.py` refuse une configuration Compose non locale ou incohérente, sans afficher les secrets.
- `proof_pg_migration.py` crée un schéma temporaire isolé pour tester 0001 → données → 0002 ; `db_transactions.py` ajoute CRUD, cinq rejets de contraintes et rollback ; `proof_local.py` offre un mode PostgreSQL explicitement confirmé avec transport n8n simulé ; `db_snapshot.py` compare les lignes après redémarrage. Scripts d'orchestration Windows/Linux ajoutés. Ces chemins PostgreSQL ne sont pas déclarés exécutés ici.
- `backup_restore.sh/.ps1` : dump temporaire privé, restauration dans une DB unique, vérification de toutes les lignes par empreintes et comptages, présence de session terminée et nettoyage. La base source est conservée. Pas de dump réel produit ici.
- `proof_api.py` utilise une échéance future relative et expurge également les secrets d'environnement dans les chaînes ; `verify_live_logs.py` compare quatre métriques de succès au parcours API live isolé. Un échec de concordance doit être examiné, et ne vaut pas réussite.
- Ajout de 7 tests, des documents d'intégration, des exemples JSON pour 24 opérations, du guide backup/restore, du rapport de sécurité et d'un exemple HTTPS non déployé. OpenAPI régénéré et comparé : mêmes méthodes et routes. Sources IA, tests d'Anass et seed inchangés ; configuration n8n principal/Gemini secours et modèles conservés.

## 3. État des exigences A–G
TERMINÉE = exécution locale prouvée pour le périmètre indiqué ; PARTIELLE = code ou simulation prouvés mais validation externe manquante ; BLOQUÉE = dépendance externe indisponible ; NON TERMINÉE = validation/action non effectuée.

| Exigence | État | Preuve / action restante |
|---|---|---|
| A1 Docker Compose PostgreSQL 16 | PARTIELLE | configuration existante et guard ; Docker non installé |
| A2 Variables d'environnement | PARTIELLE | .env.example, setup et test guard ; aucune configuration réelle fournie |
| A3 SQLAlchemy/psycopg | PARTIELLE | dialecte et dépendance déclarés ; psycopg absent, installation impossible |
| A4 migrations 0001/0002 | BLOQUÉE en PostgreSQL | migration SQLite de non-régression réussie ; script PG isolé prêt, non exécuté |
| A5 six tables et relations | PARTIELLE | introspection SQLite des modèles et test ; vérification PG préparée |
| A6 neuf index | PARTIELLE | contrôle de schéma local ; contrôle réel PG non exécuté |
| A7 CRUD, contraintes, transactions | PARTIELLE | nouveau test du helper sur SQLite avec FK actives ; test PG préparé |
| A8 inscription/login/classes/sessions | PARTIELLE | 36 requêtes HTTP locales conformes ; PG réel absent |
| A9 persistance après redémarrage PostgreSQL | BLOQUÉE | script snapshot/restart/compare prêt, pas de serveur |
| B1 scripts PowerShell/Linux | PARTIELLE | Bash syntaxe vérifiée, garde de confirmation testée ; PowerShell non disponible |
| B2 backup réel, B3 restauration réelle, B4 comparaison du contenu | BLOQUÉE | pg_dump/pg_restore/psql non disponibles ; scripts renforcés, non exécutés sur DB |
| B5 guide exact | TERMINÉE | BACKUP_RESTORE_GUIDE.md |
| C1 n8n live et C2 Gemini live | BLOQUÉE | aucun webhook autorisé ni clé ; contrôle fournisseur et TLS négatifs, pas d'appel réseau |
| C3 erreurs HTTP/timeout, C4 retry, C5 failover, C6 double panne, C7 401/403 sans fallback | TERMINÉE (simulations) | 11 tests ciblés Backend ; suite agent 102 tests ; aucun quota réel provoqué |
| C8 logs/métriques | PARTIELLE | logs expurgés, quatre métriques simulées, vérificateur de concordance testé ; valeurs réelles manquantes |
| C9 latence réelle 4 fonctions | BLOQUÉE | temps HTTP locaux mesurés, aucune latence fournisseur live |
| D JWT/scrypt/permissions/IDOR/entrées/limites/codes classe | TERMINÉE (local) | tests Backend, nouvelles protections et parcours ; concurrence/charge PostgreSQL non vérifiées |
| D CORS, HTTPS, secrets et logs | PARTIELLE | tests CORS/expurgation réussis ; origines Omar/DNS/certificats non fournis ; exemple HTTPS non exécuté |
| E1 base URL, E3/E4 guide Web/Mobile, E5 Swagger, E6 OpenAPI, E7 exemples, E8 erreurs, E9 JWT, E10 guide | TERMINÉE (documentation et API locale) | Swagger/health/OpenAPI 200 sur Uvicorn, 24 opérations, exemples JSON ; applications Omar non disponibles |
| E2 CORS exact et environnement partagé | BLOQUÉE | origines exactes, URL HTTPS et accès Omar absents |
| E parcours étudiant/enseignant et PDF | TERMINÉE (local) | 36 requêtes HTTP, PDF réel sur données fictives ; SQLite/transport simulé |
| F suite unitaire, intégration, API, sécurité, failover | TERMINÉE (local) | 135 réussis, 0 échec, 4 live ignorés (revalidation du ZIP final) ; 102 tests IA inclus |
| F PostgreSQL, n8n/Gemini live, backup/restore | BLOQUÉE | voir A/B/C ; aucun résultat réel inventé |
| G1–G5 diff, fichiers, secrets, gitignore et branche | TERMINÉE (local) | PROOFS/git-final.txt, git-diff-stat.txt, git-diff-check.txt, git-ignore.txt |
| G6 comparaison origin/dev | BLOQUÉE | dépôt partagé non fourni |
| G7 commit local | TERMINÉE (trace) | SHA enregistré dans PROOFS/git-final.txt ; historique Git non inclus dans le ZIP |
| G8 push/PR | BLOQUÉE | dépôt et autorisation absents ; procédure dans GITHUB_HANDOFF.md |
| Installation Windows | NON TERMINÉE | guide et scripts disponibles ; environnement Linux |
| Validation finale par Omar/Reda | NON TERMINÉE | nécessite environnement partagé, essais et accord équipe |

## 4. Commandes et résultats réellement obtenus

| Commande (depuis backend/) | Résultat |
|---|---|
| `python -m pytest -q -rs` (base) | 127 passed, 4 skipped in 5.22s |
| `python -m pytest -q -rs` (après corrections CORS/schema) | 130 passed, 4 skipped |
| `python -m pytest -q -rs` (après helper DB) | 131 passed, 4 skipped |
| `python -m pytest -q -rs` (après guard et vérificateur logs) | 133 passed, 4 skipped |
| `python -m compileall -q app tests scripts` | exit 0 |
| `python -m pytest -q -rs` (final) | 134 passed, 4 skipped in 7.23s |
| `python -m pytest tests/agent -q -rs` | 102 passed, 4 skipped in 0.13s (inclus dans le total) |
| `python -m pytest tests/test_backend.py -k 'provider_failure or api_n8n_fallback' -v` | 11 passed, 11 deselected in 6.51s |
| `python -m scripts.proof_local --http --output ../proofs/current/api-local.json` | 36 requêtes attendues, 4 transports simulés, Swagger/OpenAPI/health 200, PDF généré |
| `python -m scripts.verify_contract --write-openapi --proof ../proofs/current/api-local.json` (configuration SQLite temporaire) | 20 chemins, 24 opérations ; aucune modification des méthodes/routes |
| `python -m scripts.verify_contract --proof ../proofs/current/api-local.json` | schéma synchronisé, 36 requêtes, 24/24 opérations |
| `bash -n` pour chaque `scripts/*.sh` | exit 0 ; scripts PostgreSQL non exécutés avec confirmation |
| `bash scripts/validate_postgres.sh` et `bash scripts/backup_restore.sh` sans confirmation | exit 2, refus avant toute opération |
| `apt-get ... update` (timeout 10s) | exit 124, résolution deb.debian.org impossible |
| `python -m pip ... install 'psycopg[binary]>=3.2,<4'` | exit 1, aucune distribution disponible dans cet environnement |
| `python -m app.agent.provider_check` (secrets vides) | exit 1 ; n8n et Gemini non configurés |
| `python -m app.agent.n8n_tls_check` (URL vide) | exit 2 ; aucun handshake |

Les quatre tests `live` du module agent ont été ignorés par défaut, conformément au marqueur de la suite. Leur exécution exige une configuration autorisée. Ils ne sont pas des réussites. Les tests automatiques utilisent des fixtures et SQLite ; les quatre fonctions API ont traversé le véritable module d'Anass et un transport n8n simulé. Le PDF local contient les résultats d'un élève fictif. Les résultats de référence communiqués par Anass (détection précision/rappel/F1 88,9 %, classification 75 % sur 24 erreurs appariées, 10 dialogues) ne sont pas recalculés ici et ne constituent pas une validation humaine officielle.

## 5. Blocages vérifiés et décisions
- PostgreSQL : ni Docker, ni serveur, ni clients PostgreSQL, ni driver psycopg disponibles ; tentative d'installation échouée (voir PROOFS). Aucun substitut SQLite déclaré comme validation PG.
- IA : absence de N8N_WEBHOOK_URL autorisé, d'authentification éventuelle et de GEMINI_API_KEY ; aucun accès live ni secret utilisé. La politique retry/failover et les prompts fournis par Anass restent inchangés. Le vérificateur de logs est conservateur : plusieurs métriques de succès internes nécessitent une vérification manuelle, pas une validation automatique.
- CORS/HTTPS : origines exactes d'Omar, URL d'environnement, domaine et certificat non fournis. Les applications React/Expo n'ont pas été exécutées ici.
- Git : aucun remote partagé et aucun bundle Git livré dans le ZIP. Aucun push, PR ni comparaison du vrai dev. Les décisions antérieures sur join_code, provisionnement enseignant, rotation, limites IA, FR/EN et rétention doivent être validées par l'équipe. Aucun changement de contrat REST ou d'agent ajouté dans cette révision.
- Les scripts PostgreSQL/PowerShell, la restauration et la configuration HTTPS doivent être testés sur l'environnement réel avant toute annonce de disponibilité. Les preuves locales sont conservées séparément.

## 6. Livrables et décision d'acceptation
Dans le ZIP, `BACKEND_FINAL/` contient les sources ; `PROOFS/` contient les preuves expurgées de la révision initiale ; les documents racine sont également disponibles dans le code lorsque pertinent. Les copies racine de `.env.example` et `DOCKER_COMPOSE.yml` sont des références ; lancer depuis `BACKEND_FINAL/backend/`. Le ZIP est un snapshot de sources et de preuves, sans dossier `.git` ni bundle Git inclus. Le transfert de commits doit être réalisé depuis le dépôt local d’Anfer ou par intégration contrôlée des sources dans le dépôt partagé. Le rapport de sécurité décrit les limites et le guide de sauvegarde automatise les contrôles manquants.

**Verdict : développement et validation locale terminés pour ce périmètre ; validation M2 réelle partielle.** Omar peut examiner et préparer son client sur le contrat stable local. La remise officielle comme Backend opérationnel nécessite le passage PostgreSQL 16, la restauration, les quatre fonctions via chaque fournisseur réel, l'environnement partagé CORS/HTTPS, puis la revue Reda et la PR. Aucune preuve externe ne doit être inventée.


## 7. Addendum de finalisation du ZIP — 11/12/2026

Après réception de `Projet9_Backend_Pour_Omar-1.zip`, une nouvelle vérification isolée a été effectuée sur le contenu extrait :

- `python -m compileall -q app tests scripts` : réussi.
- `python -m pytest -q -rs` sans charger le `.env` privé : **135 passed, 4 skipped, 0 failed** (20.59 s). Les quatre tests live du module agent restent volontairement ignorés dans cette suite.
- `python -m scripts.proof_local --http` : Uvicorn local, Swagger/OpenAPI/health 200, **36 requêtes**, quatre appels de transport simulés, aucun échec.
- `python -m scripts.verify_contract --proof ...` : **24/24 opérations** couvertes ; 20 chemins, méthodes et routes inchangés.
- Correction d'une incohérence trouvée : Compose expose PostgreSQL sur `127.0.0.1:5433`, tandis que `.env.example`, `setup_local.py` et le fallback SQLAlchemy pointaient vers `5432`. Ces trois valeurs sont désormais alignées sur `5433` et un test de régression a été ajouté.
- Le `.env` local réel a été exclu de l'archive finale. Seul `.env.example` est livré ; il ne contient aucune clé ni mot de passe réel.
- Les exports bruts de l'évaluation IA 10 dialogues (JSON détaillé et CSV) ne sont pas présents dans le ZIP reçu ; seul le résumé des métriques est inclus. Le résumé a été annoté pour rendre cette limite explicite.

Cette revalidation n'exécute pas PostgreSQL, n8n ou Gemini en réel et ne valide pas le CORS de l'application Omar. Elle ne remplace pas les étapes d'acceptation listées plus haut. Le ZIP est prêt pour démarrer l'intégration locale d'Omar, pas pour annoncer une validation de production/M2 complète.
