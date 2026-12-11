# Note de transmission à ANFER — Backend + AI

## Objectif
Intégrer le module IA fourni dans la branche Backend FastAPI/PostgreSQL actuellement maintenue, sans écraser les routes ou migrations existantes. Le navigateur/mobile appelle le Backend uniquement ; les appels n8n et Gemini restent côté serveur.

## Architecture à conserver
- `LLM_PROVIDER=n8n` : Plan A.
- `LLM_FALLBACK_PROVIDER=gemini` : Plan B.
- Gemini prend le relais sur les pannes réseau/timeout et HTTP transitoires 408/429/5xx selon le client ; ne pas transformer une erreur 401/403 en fallback.
- Conserver la validation TLS active. Ne jamais utiliser `verify=False` ou désactiver la vérification des certificats.
- Si les deux providers échouent, remonter une indisponibilité propre (HTTP 503 / `AGENT_UNAVAILABLE` dans le contrat Backend).

## Fonctions IA à relier
Consulter `01_INTERFACE_AGENT_IA.md` pour les signatures exactes et les routes convenues :
1. `generate_reply` — réponse de dialogue.
2. `suggest_replies` — exactement trois suggestions.
3. `translate_word` — traduction contextualisée.
4. `generate_recap` — summary, encouragement, strengths, tips, errors.

Ne pas changer les signatures ou schémas Pydantic sans accord préalable. Les erreurs doivent respecter la taxonomie de `Reference_Seed_Karim_Nouimi/error_taxonomy.json`.

## Configuration
Fusionner `Configuration/.env.example` avec le `.env.example` du Backend. Garder les vrais secrets uniquement dans le `.env` privé ou secret manager du Backend. `N8N_WEBHOOK_URL` est vide intentionnellement dans l'exemple : renseigner seulement une URL autorisée par le propriétaire du workflow.

## Tests / validation à reproduire après fusion
Depuis la racine du Backend intégré :

```powershell
python -m compileall -q app/agent tests/agent
python -m pytest tests/agent -q -rs
```

Puis, depuis `ANFER/Code_IA` avec l'environnement correctement configuré :

```powershell
python -m app.agent.provider_check
python -m app.agent.n8n_tls_check
python -m app.agent.tool_smoke
```

Après autorisation d'utiliser les endpoints : relancer les quatre routes IA, simuler les pannes 429/5xx pour tester le fallback, vérifier que 401/403 n'entraînent pas de fallback, et vérifier que les deux providers indisponibles donnent une réponse 503 maîtrisée.

## Résultats IA de référence
Voir `ANASS/EVALUATION_N8N_GEMINI_FAILOVER/FINAL_RUN_2026-12-11/` :
- 10 dialogues.
- Detection P/R/F1 : 88,9 % / 88,9 % / 88,9 %.
- Classification accuracy : 75,0 % sur les 24 erreurs appariées.
- Matrice 14×14.
- Appels réussis reportés : n8n 9, Gemini 3 ; fallback 3/3 réussi.
- Tests unitaires sur poste de l'évaluation : 102 passed, 4 skipped.

Ces métriques appartiennent au système combiné n8n + Gemini fallback. Elles ne sont pas une évaluation de n8n seul et ne remplacent pas la validation par un enseignant. Les sorties n8n n'ont pas reporté les compteurs de tokens ; le workflow doit renvoyer `usage.prompt_tokens` et `usage.completion_tokens` si l'équipe veut mesurer cet usage précisément.

## Livrables attendus d'ANFER
- Branche + commit SHA de base, puis commit/PR d'intégration.
- Routes FastAPI réellement exposées + OpenAPI.
- Preuve des quatre fonctions IA accessibles via Backend.
- Preuve que les secrets ne sont pas exposés au Frontend ni dans les logs.
- Sortie des tests complets dans le dépôt intégré.
- Résultat du test de failover et comportement 503 si les deux providers échouent.
- Procédure de démarrage et `.env.example` fusionné.

## Limite explicite du pack
`BACKEND_REFERENCE/Anfer_Backend_M2_V2_reference.zip` est un snapshot de référence uniquement. Il n'est pas garanti comme étant le dernier Backend. L'intégration doit se faire dans la branche courante confirmée par ANFER.
