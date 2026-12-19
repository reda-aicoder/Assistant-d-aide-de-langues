# Résultats des tests — 11/12/2026

| Exécution | Réussis | Échecs | Ignorés |
|---|---:|---:|---:|
| Base du handoff | 127 | 0 | 4 |
| Suite finale | 134 | 0 | 4 |
| Suite agent seule (sous-ensemble) | 102 | 0 | 4 |
| Failover / panne ciblés (sous-ensemble) | 11 | 0 | 0 |

Python 3.13.5 / Linux. Les quatre skips sont `tests/agent/test_live.py` (lancement explicite avec `-m live`). Les 11 tests ciblés ont également 11 deselected. Les sous-ensembles ne s'ajoutent pas aux 134. Les sorties exactes sont dans `PROOFS/pytest.txt`, `pytest-agent.txt`, `failover.txt`, `baseline-pytest.txt` et `environment.txt`.

- Compilation réussie (exit 0).
- 36 requêtes réelles vers Uvicorn sur loopback, statuts attendus 36/36 et 24 opérations couvertes ; Swagger/OpenAPI/health 200. SQLite temporaire et transport n8n simulé (4 appels). PDF réel sur données fictives. `PROOFS/api-local.json`, `api-local.log`, `api-local.pdf`, `contract.txt`.
- Sept tests ajoutés : CORS, redaction des secrets dans le texte, vérification schema, rollback du helper CRUD/FK (SQLite), garde config, refus de mauvaise attribution fournisseur dans les logs, calcul scrypt sur compte inconnu.
- Bash : syntaxe vérifiée et confirmation obligatoire testée (exit 2 sans drapeau). PowerShell non disponible.
- PostgreSQL 16, psycopg, Docker absents ; tentative apt et pip non abouties. Migration réelle, contraintes/concurrence PostgreSQL, persistence/restart et restauration : non exécutées. Les tests SQLite ne les remplacent pas.
- Webhook n8n et clé Gemini autorisés absents : pas d'appel réel, pas de latence réelle, pas de failover live. Tests de pannes simulés réussis. Les quatre tests live restent ignorés.

Commandes pour reproduire : depuis backend, `python -m compileall -q app tests scripts`, `python -m pytest -q -rs`, `python -m pytest tests/agent -q -rs`, `python -m pytest tests/test_backend.py -k 'provider_failure or api_n8n_fallback' -v`, `python -m scripts.proof_local --http --output preuves/api-local.json`. Pour PostgreSQL et les fournisseurs live, suivre BACKUP_RESTORE_GUIDE.md et INTEGRATION_OMAR.md sur une base exclusivement fictive, avec accès autorisés.
