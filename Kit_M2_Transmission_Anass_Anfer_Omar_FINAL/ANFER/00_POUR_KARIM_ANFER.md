# Pour Karim Anfer — Backend API / PostgreSQL

## Ce qu'Anass te fournit

Le script de création de l'archive finale copiera la version actuelle de :

- `backend/app/agent/` : client Gemini multi-provider, schemas, engine, helpers, recap, guardrails, prompts, levels, costs, smoke, playground, evals.
- `backend/tests/agent/` : tests unitaires et tests live.
- `backend/.env.example` : paramètres d'environnement sans secrets.
- `backend/LLM_PROVIDERS.md` : configuration fournisseur/fallback.
- `backend/seed/` : copies de référence des scénarios, niveaux et taxonomie ; contenus appartenant à Karim Nouimi, à ne pas modifier sans son accord.
- `docs/agent.md` : documentation actuelle de l'agent, à synchroniser avec Gemini si des références historiques Claude y subsistent.

Les fichiers source sont placés dans `ANFER/Code_IA/`, `ANFER/Tests_IA/`, `ANFER/Configuration/` et `ANFER/Reference_Seed/` dans l'archive finale.

## Ce qu'il faut implémenter / confirmer

1. Le vrai point d'entrée FastAPI (`backend/app/main.py` ou équivalent) et la commande de démarrage.
2. Les routes de `COMMUN/01_CONTRAT_API_REST.md` avec JWT, rôles et propriété.
3. Le mapping des routes agent vers les 4 fonctions IA de la section ci-dessous.
4. Conversion des objets API/SQLAlchemy en `ScenarioInfo` et `Turn`, puis conversion des résultats IA en schémas de réponse JSON du contrat.
5. `AgentUnavailableError` devient HTTP 503 avec `{"detail":"...","code":"AGENT_UNAVAILABLE"}`.
6. Sauvegarde de la transcription et du recap dans la session ; fermeture idempotente ou comportement documenté.
7. Limites : 20 messages élève/session, 5 sessions/élève/jour, 500 caractères/message.
8. Logs d'usage et tests d'intégration.

## Ce qu'Anass attend de toi

- Chemin exact du backend FastAPI dans le dépôt et nom de la branche.
- Commande d'installation et de démarrage (PowerShell/Windows et environnement partagé si différent).
- URL locale de l'API et résultat de `GET /api/v1/health`.
- OpenAPI/Swagger ou liste réelle des routes.
- Schémas Pydantic / exemples réels des requêtes et réponses.
- Confirmation des 4 fonctions IA appelées, avec preuve d'une session test.
- Résultat des tests backend, migrations et seed.
- Variables d'environnement nécessaires, uniquement dans `.env.example` sans secrets.
- Bugs / décisions d'intégration à arbitrer avec Reda.

## Interface IA exacte à intégrer

Voir `ANFER/01_INTERFACE_AGENT_IA.md`. Ne pas changer les signatures sans accord de Reda et Anass.
