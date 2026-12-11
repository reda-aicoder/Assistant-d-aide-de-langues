# Résultats finaux des tests — module IA n8n / Gemini

Date du run communiqué : **11 décembre 2026**.

## Tests locaux et smoke tests live

```text
102 passed, 4 skipped
N8N TLS CHECK: OK (TLSv1.3)
STRUCTURED OUTPUT: OK
provider=n8n model=openai/gpt-oss-120b
required_fields=5
```

Le smoke test texte a également répondu `Bonjour !` via n8n (`groq:openai/gpt-oss-120b`). Les 4 tests pytest ignorés sont les tests live du fichier `test_live.py`, désactivés par défaut dans le run de tests unitaires ; ils ne doivent pas être confondus avec les smoke tests live lancés manuellement.

## Évaluation finale opérationnelle

- 10 dialogues.
- Detection TP / FP / FN : 24 / 3 / 3.
- Detection Precision / Recall / F1 : **88,9 % / 88,9 % / 88,9 %**.
- Classification Accuracy : **75,0 % (18/24)**.
- Matrice de confusion : **14 × 14**.
- Appels réussis reportés : n8n 9, Gemini 3.
- Échecs du principal : 3 ; fallback attempts : 3 ; fallback success : 3 ; fallback failures : 0.

Voir `ANASS/EVALUATION_N8N_GEMINI_FAILOVER/FINAL_RUN_2026-12-11/` pour le JSON complet et les CSV.

## Notes techniques à transmettre

- Le run a observé des erreurs temporaires SSL/502 côté n8n et un HTTP 503 temporaire côté Gemini. Les retries/fallback ont permis de compléter les 10 dialogues.
- Les compteurs tokens n8n sont à zéro dans le rapport car le workflow n'a pas remonté de `usage.prompt_tokens` / `usage.completion_tokens`. Ce n'est pas une preuve que les appels n'ont consommé aucun token.
- Les scores mesurent le système combiné n8n Plan A + Gemini Plan B, non n8n seul.
- Les sorties doivent être validées par l'enseignant avant toute revendication de validation pédagogique officielle.
