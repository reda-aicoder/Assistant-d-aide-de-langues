> **Document historique.** Pour la livraison du 11/12/2026, lire `../BACKEND_FINAL_REPORT.md` et `../backend/README.md` en priorité. Les anciens résultats ne sont pas les résultats de la version actuelle.

# V3 — Finalisation Backend M2 (candidat à validation)

Base : Anfer_Backend_M2_V2.zip. Référence : Plan_detaille_Anfer_Finalisation_Backend_IA_M2.pdf, pages 1–8.

## Corrections réalisées
- Join Code : 16 caractères hexadécimaux pour les nouvelles classes, contrainte unique de la DB et jusqu'à 5 nouvelles générations en cas de collision. Échec final 422, comme un conflit de données existant. Les réponses élève de POST /classes/join et GET /classes n'incluent plus join_code. Seul le propriétaire enseignant le reçoit. L'OpenAPI candidat rend le champ facultatif ; modification de schéma à faire approuver par Reda/Omar avant fusion. L'ancien contrat est conservé comme référence. Les codes historiques restent utilisables jusqu'à rotation autorisée.
- Rotation : `python -m app.rotate_join_codes` affiche un comptage ; `python -m app.rotate_join_codes --apply` nécessite confirmation explicite, sauvegarde, accord Reda et communication aux enseignants. Ne touche pas les adhésions. Réalisée uniquement sur base fictive en test automatisé.
- Limites IA proposées pour le pilote : help 10/min/utilisateur, translate 15/min/utilisateur, toutes sessions confondues. HTTP 429 / LIMIT_REACHED et Retry-After. À confirmer par Anass et Reda. Les limites V2 restent. Les compteurs sont en mémoire, un seul worker ; redémarrage réinitialise les compteurs. Les requêtes invalides avant Pydantic ne sont pas couvertes : limite proxy nécessaire en production. En environnement local, utiliser `--no-proxy-headers` ; en environnement partagé configurer une chaîne de proxies de confiance.
- Audit enseignants : `python -m app.audit_teachers` liste les comptes localement, sans afficher mots de passe ou tokens. Comparer à la liste approuvée. `python -m app.audit_teachers --revoke-id UUID` après accord Reda, sauvegarde et plan de transfert des classes. Confirmation explicite exigée ; role interne disabled bloque connexion et JWT existants, préserve les données. Aucune révocation sur vraie DB exécutée. Ne pas partager les identités affichées. Processus à approuver ; prévoir réattribution des classes avec l'équipe avant désactivation.
- Tests supplémentaires : confidentialité, collision, rate limit par utilisateur sur plusieurs sessions, panne 503 des quatre fonctions avec absence de mutation, contexte/historique/traduction, JWT expiré ou invalide, révocation, rotation. Les tests V2 restent.
- Le module agent et le seed sont conservés octet pour octet. Aucune nouvelle route, aucun changement des signatures IA ni de la taxonomie. 20 chemins / 24 opérations. FR/EN seulement (6 + 6) ; arabe non implémenté, décision produit requise.

## Preuves réellement produites ici
- `../tests-resultats.txt` : compilation, 96 tests passés, 4 live ignorés, aucun échec. SQLite isolé, IA simulée pour les tests Backend, tests agent hors réseau.
- `preuve-api-locale-simulee.json` : 14 requêtes effectivement exécutées par FastAPI TestClient, données fictives, SQLite migré et seedé, IA simulée, JWT et join_code masqués. Ne constitue PAS une preuve Gemini ou PostgreSQL. Exemples de format pour Omar, pas d'URL déployée.
- Migration Alembic 0001 et seed répété sur SQLite : 12 scénarios publics (6 FR/6 EN), aucune duplication.
- `openapi.json` : copie générée de la V3 candidate, mêmes 24 opérations. Contrat à approuver.
- Aucun Docker/serveur PostgreSQL 16 ni clé Gemini disponible dans cet environnement. Pas de preuve Docker healthy, migration PostgreSQL, restauration réelle, appels Gemini live, captures Swagger live, déploiement, PR distante ou approbation équipe. Scripts PowerShell fournis mais non exécutés ici.

## Exécution Windows (base exclusivement fictive, depuis backend/)
1. `py -3.11 -m venv .venv`
2. `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
3. `.\.venv\Scripts\python.exe -m scripts.setup_local` (saisie masquée de la clé ; génère secrets forts, refuse d'écraser .env). Si .env existe, vérifier manuellement cohérence DATABASE_URL et POSTGRES_PASSWORD. Ne jamais supprimer un volume existant pour corriger un mot de passe. Démarrer Docker Desktop.
4. `powershell -ExecutionPolicy Bypass -File scripts/collect.ps1 -ConfirmTestDb` : compile, pytest, Docker, migration, seed deux fois et preuve PostgreSQL 16. Consulter `preuves/` ; vérifier l'absence de secrets avant partage.
5. Terminal 1 : `.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-proxy-headers --log-config scripts/logging.json 2>&1 | Tee-Object preuves/serveur-live.txt`.
6. Terminal 2 : `Invoke-RestMethod http://127.0.0.1:8000/api/v1/health` ; ouvrir http://127.0.0.1:8000/docs. Health ne prouve que la réponse API.
7. Vérifier dans .env : LLM_PROVIDER=gemini, LLM_FALLBACK_PROVIDER vide, GEMINI_API_KEY privée, GEMINI_MODEL=gemini-3.5-flash-lite, GEMINI_HELPER_MODEL=gemini-3.1-flash-lite, pas de surcharge d'environnement. Modèles repris du plan, disponibilité réelle à vérifier avec Anass. `.\.venv\Scripts\python.exe -m scripts.proof_api --confirm-test-db` crée des comptes fictifs et écrit preuves/api-live.json. Contrôler les 4 statuts et les logs app.agent.usage (modèle, rôle, tokens, latence, prompt_version). Une réponse 503/429/timeout = échec à documenter et analyser, pas un succès. Ne pas attribuer un résultat à Gemini sans logs de la même exécution. Capturer les 4 réponses Swagger avec comptes fictifs, masquer secrets.
8. `.\.venv\Scripts\python.exe -m pytest tests/agent/test_live.py -m live -v` : tests originaux non modifiés. Conserver résultats et logs expurgés. Test de panne automatisé : `.\.venv\Scripts\python.exe -m pytest tests/test_backend.py -k provider_failure -v`.
9. Arrêter les écritures sur la DB de test, exécuter `powershell -ExecutionPolicy Bypass -File scripts/backup_restore.ps1 -ConfirmTestDb 2>&1 | Tee-Object preuves/backup-restore.txt`. Dump dans conteneur, nouvelle base isolée, vérification 12 scénarios publics et comptages des 7 tables, nettoyage des artefacts temporaires. Jamais en production.
10. Relire `PASSATION_M2.md` avant toute fusion. Pas de déclaration « prêt pour Omar » avant validation des gates.

## Politique et limites
CORS : obtenir l'origine Web exacte d'Omar. HTTPS/TLS obligatoire en partagé/public. DB liée à localhost, secrets hors Git et hors frontend ; production nécessite gestion des secrets, proxy TLS, limite distribuée, sauvegardes chiffrées et test de restauration. Politique de rétention proposée V2 : 90 jours après pilote et 30 jours pour backups, non automatisée, à approuver. Pas de données réelles dans les preuves. Pas de vérification de bundle frontend possible ici.
