# Guide d'intégration n8n + Gemini — à exécuter par Anfer

Ce guide accompagne `Code_IA/`, `Tests_IA/` et `Configuration/`. Il ne remplace pas la responsabilité d'Anfer sur son Backend, ses migrations ou la base de données.

## Étape 1 — Choisir la vraie base Git

Dans le dépôt Backend d'Anfer :

```powershell
git status --short
git fetch --all --prune
git branch -avv
git log --all --graph --decorate --oneline -30
```

Identifier la dernière branche Backend stable et la dernière version IA complète. Ne pas utiliser automatiquement l'ancienne branche `feature/anass-ia-v5`. Créer une branche d'intégration convenue avec Reda.

## Étape 2 — Fusionner le code IA

Copier/merger :

- `Code_IA/app/agent/` vers `backend/app/agent/` ;
- `Tests_IA/tests/agent/` vers `backend/tests/agent/` ;
- les JSON `Reference_Seed_Karim_Nouimi/` vers le dossier seed après comparaison manuelle.

Ne pas supprimer les tests, routes, modèles, migrations ou ressources Backend existants. Le client n8n utilise uniquement la bibliothèque standard Python ; les autres dépendances existantes de l'agent restent à déclarer dans le fichier de dépendances réel du Backend.

## Étape 3 — Fusionner la configuration

Fusionner `Configuration/.env.example` avec le `.env.example` du Backend. Conserver `DATABASE_URL`, JWT, CORS, PostgreSQL et toutes les autres variables. Créer le `.env` privé à partir de l'exemple local et renseigner les clés propres à l'environnement.

Ne pas réutiliser un webhook tiers sans autorisation. La variable `N8N_WEBHOOK_URL` est laissée vide intentionnellement. Si le propriétaire accorde l'accès, renseigner son URL et, si nécessaire, un en-tête d'authentification projet dédié.

## Étape 4 — Vérifier le workflow n8n

Le workflow doit accepter `POST {"prompt":"..."}` et retourner un JSON contenant `content`.

- Dialogue / traduction : `content` est une chaîne de texte.
- Suggestions : `content` est une chaîne JSON avec `suggestions` (exactement 3 chaînes).
- Recap : `content` est une chaîne JSON avec `summary`, `encouragement`, `strengths`, `tips`, `errors`.
- Tokens : ajouter `usage.prompt_tokens` et `usage.completion_tokens` si le fournisseur les rend disponibles.
- Quota : retourner HTTP 429 ; panne serveur : HTTP 5xx ; authentification : HTTP 401/403.

Le client accepte aussi certains enveloppes `ok:false`, mais il est préférable de renvoyer les vrais statuts HTTP. Ne jamais désactiver la vérification TLS.

## Étape 5 — Valider l'agent localement

Depuis le Backend intégré :

```powershell
python -m compileall -q app/agent tests/agent
python -m pytest tests/agent -q -rs
python -m pytest tests/agent/test_n8n.py -v
```

Attendu sur la version transmise : 95 passed, 4 skipped. Le résultat peut varier si le code d'Anfer ou les dépendances diffèrent ; conserver la vraie sortie d'exécution.

## Étape 6 — Tester live après autorisation

- Démarrer FastAPI.
- Exécuter le smoke test et vérifier `provider`, `upstream_provider`, `model`.
- Appeler chaque route API réelle : message, help, translate, end.
- Tester la panne n8n avec une simulation contrôlée du statut 429/5xx, sans épuiser un vrai quota.
- Vérifier que Gemini prend le relais et que la route répond correctement.
- Tester 401/403 : pas de fallback.
- Vérifier le 503 propre si les deux fournisseurs échouent.

## Étape 7 — Produire le rapport n8n distinct

Relancer le mode recap sur les transcriptions annotées réelles, avec `LLM_PROVIDER=n8n` et `LLM_FALLBACK_PROVIDER=` pendant la mesure, afin que le score corresponde à n8n seul. Si n8n est indisponible, arrêter le run au lieu de mélanger des réponses Gemini au jeu n8n.

Comparer Precision, Recall, F1, category accuracy, erreurs inventées, erreurs non annotées et latence avec l'ancien rapport Gemini. La validation humaine doit être refaite séparément pour n8n si le projet veut annoncer une validation pédagogique n8n.

## Étape 8 — Remettre la livraison à Omar

Anfer remet à Omar le Backend validé, OpenAPI, URL de base, commande de démarrage, exemples JSON et détails CORS/auth. Omar consomme les routes FastAPI ; il ne branche jamais n8n ou Gemini directement.
