# Configuration des fournisseurs IA — Projet 9

## Architecture recommandée pour la livraison M2

```env
LLM_PROVIDER=n8n
LLM_FALLBACK_PROVIDER=gemini
```

- **Plan A — n8n** : le Backend envoie un POST JSON au webhook configuré par `N8N_WEBHOOK_URL`. Le body transmis est `{"prompt":"..."}`.
- **Plan B — Gemini** : le Backend utilise `GEMINI_API_KEY` directement si le workflow n8n est absent/non configuré ou échoue sur une panne récupérable.
- Le Frontend et le mobile n'appellent jamais n8n ou Gemini directement. Ils appellent uniquement l'API FastAPI.
- N'utiliser que le webhook n8n appartenant à l'équipe ou explicitement autorisé par son propriétaire. Ne pas demander ni copier la clé personnelle du propriétaire.

## Variables n8n

| Variable | Usage |
|---|---|
| `N8N_WEBHOOK_URL` | URL HTTPS du Webhook Production autorisé |
| `N8N_TIMEOUT_S` | Timeout HTTP du client n8n (défaut 60 s) |
| `N8N_MODEL_LABEL` | Modèle de secours d'affichage si `model` absent dans la réponse |
| `N8N_AUTH_HEADER_NAME` | Nom d'en-tête facultatif fourni/accepté par le propriétaire |
| `N8N_AUTH_HEADER_VALUE` | Valeur secrète facultative, locale au Backend uniquement |

## Contrat HTTP n8n

Requête envoyée :

```json
{"prompt":"instructions système + transcript + contrat JSON éventuel"}
```

Réponse attendue pour une réponse textuelle :

```json
{
  "provider":"groq:openai/gpt-oss-120b",
  "model":"openai/gpt-oss-120b",
  "content":"Bonjour !",
  "tried":{}
}
```

Pour `suggest_replies` et `generate_recap`, `content` doit être une chaîne contenant un objet JSON valide, sans texte extérieur (les fences ```json sont tolérées). Le client convertit cette chaîne en `LLMResult.tool_input`, ensuite validé par la logique et les schémas existants.

Pour mesurer les tokens, le workflow devrait ajouter :

```json
"usage":{"prompt_tokens":123,"completion_tokens":45}
```

Sans `usage`, le client conserve 0 pour ces compteurs ; cela ne signifie pas que l'appel n'a consommé aucun token.

## Erreurs et fallback

| Erreur n8n | Fallback Gemini |
|---|---|
| HTTP 408 | Oui |
| HTTP 429 / quota | Oui |
| HTTP 5xx | Oui |
| Erreur réseau / timeout / SSL | Oui, avec validation TLS toujours activée |
| HTTP 401 / 403 | Non |
| Configuration URL invalide | Non |
| Erreur de contrat non transitoire | Non, sauf erreur de réponse mappée explicitement 502 |

Si le workflow retourne HTTP 200 avec un enveloppe `{"ok":false,"error":{"code":"QUOTA_EXCEEDED"}}`, le client la transforme en erreur 429. Il est toutefois préférable que le workflow renvoie le véritable statut HTTP 429/5xx.

Si les deux fournisseurs échouent, l'agent remonte `AgentUnavailableError`; la route Backend doit répondre HTTP 503 / `AGENT_UNAVAILABLE`. Aucun recap ne doit être inventé en cas de panne.

## Fournisseurs directs encore disponibles

Les autres fournisseurs existants (Gemini, Groq, OpenRouter, DeepSeek, Mistral, Anthropic si installé) restent supportés par `LLM_PROVIDER`. Le fallback n8n → Gemini doit être testé indépendamment.

## Évaluation avec le fallback actif

Le script `Configuration/PowerShell/Run-Evaluation-N8N-10.ps1` évalue le mode opérationnel demandé : `LLM_PROVIDER=n8n` et `LLM_FALLBACK_PROVIDER=gemini` restent actifs pendant le smoke test et les 10 dialogues annotés. Il lance d'abord les tests unitaires, vérifie que les deux fournisseurs sont configurés, puis demande une confirmation avant les appels réels.

Le rapport JSON enregistre `usage.by_provider` (appels effectivement réussis par fournisseur) et `usage.failover` (échecs du principal, tentatives et réussites du fallback). La matrice de confusion produite dans ce mode mesure le **système en mode failover**. Si Gemini intervient, les résultats ne doivent pas être présentés comme une mesure n8n seul. Une panne n8n 401/403 ne déclenche pas le fallback ; une panne réseau/SSL, un timeout, 408, 429 ou 5xx le déclenche.

Le script utilise le jeu de 10 dialogues `ANASS/EVALUATION_GEMINI/annotated_dialogues` et la taxonomie de 14 catégories du dossier `ANFER/Reference_Seed_Karim_Nouimi`. Il exporte une matrice dense 14 × 14, les métriques par catégorie, les cas FP/FN et un résumé Markdown. Le fichier `.env` local n'est pas modifié par le script d'évaluation.

Commande depuis `ANFER/Code_IA` :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
& ..\Configuration\PowerShell\Run-Evaluation-N8N-10.ps1
```

## Timeout et coûts

Configuration de départ recommandée après le pilote : `N8N_TIMEOUT_S=90`, `AGENT_TIMEOUT_S=90`, `AGENT_RETRY_DELAY_S=2.0`. Ce réglage augmente le délai d'attente ; il ne garantit pas que le workflow upstream répondra toujours à temps.

Les variables `PRICE_*` concernent uniquement un appel Gemini direct. Pour n8n, le module `costs.py` utilise exclusivement `N8N_PRICE_*` et refuse le calcul tant que ces prix ne sont pas renseignés. Ne pas appliquer les prix Gemini au modèle upstream du workflow. `avg_from_usage()` refuse aussi une mesure si les compteurs de tokens n8n sont absents.

## Sécurité

- `backend/.env` ne doit jamais être versionné ou transmis.
- Le `.env.example` contient uniquement des valeurs vides pour les secrets.
- Pas de clé API Gemini/Groq/n8n dans le navigateur, le mobile, les prompts, les captures ou les logs.
- Ne jamais désactiver la vérification TLS.
- Le contenu des messages et les données personnelles ne sont pas journalisés.


## Appliquer la configuration au `.env` local

Le ZIP fournit `PowerShell/Configure-Projet9-N8N.ps1`. Ce script doit être exécuté sur le poste du projet avec `-BackendPath` pointant vers le Backend local. Il crée une sauvegarde du `.env`, conserve l'URL webhook locale existante ou demande une URL HTTPS autorisée, configure les timeouts initiaux à 90 s, puis demande une nouvelle clé Gemini avec saisie sécurisée. Il ne faut pas transmettre le `.env` ou sa sauvegarde.
