# État et résultats de la partie IA — état communiqué au 08/12/2026

| Élément | État / résultat |
|---|---|
| Fournisseur principal | Gemini |
| Modèle dialogue | `gemini-3.5-flash-lite` testé |
| Modèle recap | `gemini-3.5-flash-lite` testé |
| Modèle helper | `gemini-3.1-flash-lite` testé |
| Version prompt | `1.1.0` |
| Tests unitaires `tests/agent` | `82 passed, 4 skipped` communiqué par Anass |
| Smoke | réponse Gemini `Bonjour, friend!` reçue, 14 tokens entrée / 4 sortie sur cet appel de smoke |
| Live tests | une exécution ultérieure communiquée : 4/4 passed ; un essai antérieur a eu un 503 transitoire sur helper. À relancer après intégration |
| Détection automatique sur 10 transcriptions | TP 23, FP 0, FN 4 ; recall 85,2 %, precision 100 %, F1 92,0 % |
| Classification automatique | 17/23 catégories correctes, soit 73,9 % |
| Erreurs inventées après filtre | 0 % dans le rapport partagé |
| Validation pédagogique | Anass confirme l'accord de Karim Nouimi et de l'enseignant à 95,2 % (40/42) |
| Coût estimatif Standard Paid | 0,00592 USD / session type ; 0,02960 USD / jour à 5 sessions, estimation non facturée |

## Réserve coût

Moyennes recap mesurées sur 20 appels : 1 603 tokens entrée et 284 sortie par appel. Moyennes dialogue (900/60) et helper (700/60) encore provisoires dans le calcul actuel. Les tarifs et le statut Free/Paid doivent être vérifiés dans le compte Google utilisé avant tout engagement budgétaire.

## À refaire après fusion

- Lancer `python -m compileall -q app/agent`.
- Lancer `python -m pytest tests/agent -q`.
- Lancer les live tests avec le fournisseur réellement configuré, en acceptant qu'un service distant puisse répondre 429/503 de façon transitoire ; enregistrer la sortie réelle.
- Vérifier les logs d'un parcours API réel avec `fn`, `role`, `model`, `input_tokens`, `output_tokens`, `latency_ms`, `prompt_version`.
