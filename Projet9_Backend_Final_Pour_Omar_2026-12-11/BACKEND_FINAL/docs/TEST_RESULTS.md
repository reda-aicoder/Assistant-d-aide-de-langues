# Résultats de tests — paquet final du 11/12/2026

| Exécution | Réussis | Échecs | Ignorés |
|---|---:|---:|---:|
| Suite du ZIP source | 134 | 0 | 4 |
| Revalidation après correction port PostgreSQL + test setup_local | **135** | **0** | **4** |
| Suite agent seule (sous-ensemble historique) | 102 | 0 | 4 |
| Failover ciblé (sous-ensemble historique) | 11 | 0 | 0 |

Environnement de revalidation : Python 3.13.5 / Linux, `.env` privé non chargé, SQLite pour les tests. Les quatre skips sont `tests/agent/test_live.py`, qui requièrent une exécution explicite et des accès live autorisés.

Preuves actuelles dans `../backend/preuves/` :
- `compile-final-package.txt` : compilation réussie.
- `pytest-final-package.txt` : 135 passed, 4 skipped.
- `api-local-final-package.json` : 36 requêtes HTTP locales, quatre appels IA simulés.
- `contract-final-package.txt` : 24/24 opérations couvertes, 20 chemins.

L’API locale utilise Uvicorn sur loopback et SQLite temporaire ; le transport n8n est simulé. Ces tests ne valident pas PostgreSQL 16, le webhook n8n, Gemini live, le backup/restore PostgreSQL, le CORS d’Omar ni les applications React/Expo.
