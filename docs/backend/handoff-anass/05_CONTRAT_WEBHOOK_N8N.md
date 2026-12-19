# Contrat d'intégration du Webhook n8n — Projet 9

## Objectif

Le Backend FastAPI appelle le fournisseur IA via n8n en Plan A. Gemini, avec une clé appartenant au projet et conservée côté serveur, est le Plan B. Le navigateur et l'application mobile appellent uniquement FastAPI.

## Requête

- Méthode : `POST`
- URL : `N8N_WEBHOOK_URL` (ne pas préremplir une URL appartenant à un tiers sans autorisation)
- En-têtes : `Content-Type: application/json`, `Accept: application/json`
- Authentification : en-tête facultatif configuré avec `N8N_AUTH_HEADER_NAME` / `N8N_AUTH_HEADER_VALUE` uniquement si le propriétaire fournit un accès au projet.
- Corps :

```json
{"prompt":"..."}
```

Le `prompt` contient les instructions système, l'historique de conversation et, lorsque nécessaire, le schéma de sortie structuré.

## Réponse textuelle

```json
{
  "provider":"groq:openai/gpt-oss-120b",
  "model":"openai/gpt-oss-120b",
  "content":"Bonjour !",
  "tried":{}
}
```

## Réponse structurée

Pour `submit_suggestions` et `submit_recap`, `content` doit contenir une chaîne JSON correspondant au schéma demandé. Exemple de suggestions :

```json
{
  "provider":"groq:openai/gpt-oss-120b",
  "model":"openai/gpt-oss-120b",
  "content":"{\"suggestions\":[\"A\",\"B\",\"C\"]}"
}
```

Exemple recap (format simplifié) :

```json
{
  "provider":"groq:openai/gpt-oss-120b",
  "model":"openai/gpt-oss-120b",
  "content":"{\"summary\":\"...\",\"encouragement\":\"...\",\"strengths\":[],\"tips\":[],\"errors\":[]}"
}
```

Le Backend continue de valider les sorties avec les schémas existants et les contrôles anti-hallucination. Le modèle n'est pas autorisé à court-circuiter ces validations.

## Compteurs de tokens

Pour alimenter les métriques d'usage, le workflow devrait retourner :

```json
"usage":{"prompt_tokens":123,"completion_tokens":45}
```

Si `usage` est absent, les appels fonctionnent mais les compteurs sont à zéro et les estimations de coût n8n ne sont pas calculables de façon fiable.

## Gestion des erreurs

Préférer de vrais statuts HTTP :
- 408 / 429 : timeout upstream / quota ;
- 5xx : indisponibilité du workflow ou du fournisseur ;
- 401 / 403 : authentification/autorisation ; pas de fallback automatique.

Pour un quota, ne pas répondre HTTP 200 avec une chaîne « quota exceeded ». Si un HTTP 200 avec enveloppe d'erreur est inévitable, la réponse doit être structurée, par exemple :

```json
{"ok":false,"error":{"code":"QUOTA_EXCEEDED","message":"Quota exhausted"}}
```

L'adaptateur transforme les codes connus en statut approprié. Toute autre réponse doit contenir `content` sous le format attendu.

## Règles de sécurité

- Utiliser seulement un webhook explicitement autorisé pour le Projet 9.
- Ne pas récupérer, demander ou enregistrer la clé personnelle du propriétaire n8n/Groq.
- Stocker les secrets dans l'environnement privé du Backend, jamais dans Git ou le Frontend.
- Conserver la vérification TLS ; ne pas utiliser de contexte SSL non vérifié.
- Ne pas journaliser les prompts, transcriptions, clés ou tokens JWT.
