# Configuration des fournisseurs IA — Projet 9

## Choisir le fournisseur principal

Dans `backend/.env`, modifiez uniquement `LLM_PROVIDER` :

```env
LLM_PROVIDER=claude
# ou gemini, groq, openrouter, deepseek, mistral
```

Les clés et les modèles de chaque fournisseur sont configurés séparément dans le même fichier. Vous pouvez donc changer de fournisseur sans modifier le code Python.

## Fournisseurs pris en charge

| Valeur de `LLM_PROVIDER` | Clé | Modèle | Endpoint par défaut |
|---|---|---|---|
| `claude` | `ANTHROPIC_API_KEY` | `CLAUDE_MODEL` | API Anthropic native |
| `gemini` | `GEMINI_API_KEY` | `GEMINI_MODEL` | Gemini OpenAI-compatible |
| `groq` | `GROQ_API_KEY` | `GROQ_MODEL` | Groq OpenAI-compatible |
| `openrouter` | `OPENROUTER_API_KEY` | `OPENROUTER_MODEL` | OpenRouter |
| `deepseek` | `DEEPSEEK_API_KEY` | `DEEPSEEK_MODEL` | DeepSeek |
| `mistral` | `MISTRAL_API_KEY` | `MISTRAL_MODEL` | Mistral |

Les champs `*_DIALOGUE_MODEL`, `*_RECAP_MODEL` et `*_HELPER_MODEL` sont facultatifs. S'ils sont remplis, ils remplacent le modèle général pour la fonction concernée.

## Fallback automatique (Plan B)

Exemple : Claude prioritaire, Gemini en secours :

```env
LLM_PROVIDER=claude
LLM_FALLBACK_PROVIDER=gemini
```

- Si la clé du fournisseur principal est absente, le fournisseur de secours configuré est utilisé directement.
- Si l'appel principal échoue, le système tente le fournisseur de secours.
- Si les deux fournisseurs sont indisponibles, l'agent renvoie `AgentUnavailableError` (503 côté API).
- Pour désactiver le fallback : `LLM_FALLBACK_PROVIDER=`.

Pour passer à Gemini comme fournisseur principal, changez simplement `LLM_PROVIDER=gemini`. Vous pouvez garder Claude comme secours avec `LLM_FALLBACK_PROVIDER=claude`.

## Installation

1. Copier `backend/.env.example` vers `backend/.env`.
2. Remplir les clés API des fournisseurs que vous voulez utiliser.
3. Vérifier que le nom du modèle existe dans votre compte et est accessible avec votre clé.
4. Redémarrer le backend après chaque modification du `.env`.

## Notes

- Les fournisseurs autres que Claude utilisent une API au format compatible OpenAI via HTTP.
- Les noms de modèles et les quotas sont définis par chaque fournisseur et peuvent évoluer. Vérifiez le nom exact dans la console du fournisseur.
- Les clés vides sont ignorées. Une clé valide est nécessaire pour utiliser un fournisseur.
- Ne jamais partager ni pousser `backend/.env` sur GitHub. Seul `.env.example`, sans clés réelles, doit être versionné.
- Les noms `anthropic`, `openai-compatible` et les anciennes variables `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`, `DIALOGUE_MODEL`, `RECAP_MODEL`, `HELPER_MODEL` restent acceptés pour compatibilité avec les anciennes configurations.
