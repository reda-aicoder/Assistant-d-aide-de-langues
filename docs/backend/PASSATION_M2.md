# Fiche de passation M2 — actualisation 11/12/2026

Candidat intégré à partir de la V4 locale et du handoff final d'Anass. Voir `../BACKEND_FINAL_REPORT.md` pour les preuves et blocages détaillés, et `INTEGRATION_OMAR.md` pour le Frontend.

| Élément | État |
|---|---|
| Branche locale | feature/anfer-final-handoff ; preuves Git dans le pack |
| API | 24 opérations / 20 chemins vérifiés ; 36 requêtes HTTP locales conformes |
| Tests | 127 passés, 4 live ignorés ; 102 tests IA passés, mêmes 4 ignorés |
| Agent | 20 fichiers sources, 12 fichiers de tests et 4 fichiers seed identiques au handoff final |
| DB | migration SQLite 0001→0002 sans perte des données fictives ; PostgreSQL 16 réel bloqué |
| IA | quatre fonctions via agent réel et transport n8n simulé ; 11 tests de panne/failover simulés |
| PDF | PDF réel généré par le Backend avec données fictives |
| Contrat | OpenAPI généré et synchronisé ; schéma join_code et décisions V3 à valider |
| Live | n8n/Gemini, PostgreSQL, restauration et URL partagée non prouvés |
| Git distant | dépôt non communiqué, PR non créée |

## Approbations et remises
Reda/Omar : join_code absent pour l'élève, procédure enseignant et rotation, contrat des réponses et branche cible. Anass/Reda : limites aide/traduction, modèles, traitement des métriques absentes et logs du module hors Backend. Reda/Karim Nouimi : arabe (non implémenté), rétention/consentement et accès. Omar : URL et origines CORS. Le Backend n'appelle que des services autorisés ; le Frontend appelle exclusivement FastAPI.

La remise officielle exige les preuves PostgreSQL et IA live séparées, la restauration réussie, l'accès CORS/HTTPS, le contrat approuvé et la PR. Ne pas utiliser des données d'élèves réels pour la validation.
