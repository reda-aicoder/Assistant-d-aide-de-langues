# Passation Frontend — Projet 9 / Backend Anfer

Statut : candidat local testé, **ne pas présenter comme backend partagé validé** avant les preuves PostgreSQL et IA live et l'accord Reda. Les 24 opérations REST restent identiques au handoff. Les réponses d'erreur OpenAPI décrivent désormais le vrai couple `detail`/`code`, sans changer les statuts runtime.

## Connexion et environnements
- Base locale sur le PC hébergeant FastAPI : `http://127.0.0.1:8000/api/v1`.
- Swagger : `/docs` à la racine du serveur ; schéma : `/openapi.json`.
- Configurer côté client une variable `VITE_API_BASE_URL` ou `EXPO_PUBLIC_API_BASE_URL` avec l'URL réellement fournie par l'équipe, sans clé IA. Aucun appel direct à n8n ou Gemini depuis React/Expo.
- `localhost` sur le téléphone désigne le téléphone. Utiliser un environnement HTTPS partagé autorisé ; pour un pilote LAN seulement, adresse LAN de l'hôte et configuration réseau approuvées. Ne pas publier le port PostgreSQL.
- Omar fournit l'origine web exacte (schéma + hôte + port) pour `CORS_ORIGINS`. Séparer les origines par virgules, sans chemin ; le navigateur peut lire les en-têtes Retry-After et Content-Disposition après la correction CORS. Ne pas mettre de secret dans une variable `EXPO_PUBLIC_*`.
- Toutes les routes hors health, register et login utilisent `Authorization: Bearer <JWT>`. Expiration 24 h. Gérer un 401 en proposant une nouvelle connexion. Ne pas écrire le JWT dans les logs ou captures.

## Parcours et endpoints
| Méthode | Route relative à /api/v1 | Accès |
|---|---|---|
| GET | /health | public |
| POST | /auth/register | étudiant ; teacher public refusé |
| POST | /auth/login | public |
| GET | /auth/me | connecté |
| POST | /classes | enseignant |
| GET | /classes | connecté |
| POST | /classes/join | étudiant |
| GET | /classes/{id}/students | enseignant propriétaire |
| GET | /scenarios?language=fr&class_id=... | connecté |
| POST | /scenarios | enseignant |
| PUT | /scenarios/{id} | enseignant propriétaire |
| DELETE | /scenarios/{id} | enseignant propriétaire |
| POST | /classes/{id}/assignments | enseignant propriétaire |
| GET | /classes/{id}/assignments | membre autorisé |
| GET | /me/assignments | étudiant |
| POST | /sessions | étudiant |
| POST | /sessions/{id}/messages | étudiant propriétaire |
| POST | /sessions/{id}/help | étudiant propriétaire |
| POST | /sessions/{id}/translate | étudiant propriétaire |
| POST | /sessions/{id}/end | étudiant propriétaire |
| GET | /sessions/{id} | étudiant propriétaire |
| GET | /me/sessions | étudiant |
| GET | /classes/{id}/dashboard | enseignant propriétaire |
| GET | /classes/{id}/report.pdf | enseignant propriétaire |

Pour les requêtes/réponses typées, utiliser `openapi.json`. `handoff-anass/02_EXEMPLES_JSON.md` contient les exemples contractuels. `PROOFS/api-local.json` (à la racine de la livraison) contient **36 requêtes et réponses effectivement obtenues** via Uvicorn sur SQLite/IA simulée, couvrant toutes les 24 opérations. Les JWT, passwords, join codes et instructions internes sont expurgés de ces preuves. `PROOFS/api-local.pdf` est le vrai PDF généré sur données fictives, pas un exemple dessiné à la main.

### Exemples de commandes client (données fictives)
```js
const BASE = import.meta.env.VITE_API_BASE_URL;
async function api(path, {token, method='GET', body}={}) {
  const response = await fetch(`${BASE}${path}`, {
    method,
    headers: {...(token ? {Authorization: `Bearer ${token}`} : {}),
      ...(body === undefined ? {} : {'Content-Type': 'application/json'})},
    ...(body === undefined ? {} : {body: JSON.stringify(body)})
  });
  if (response.headers.get('content-type')?.includes('application/pdf') && response.ok) return response.blob();
  const result = await response.json();
  if (!response.ok) throw Object.assign(new Error(result.detail), {status: response.status, code: result.code, retryAfter: response.headers.get('Retry-After')});
  return result;
}
```
Pour Expo, utiliser `process.env.EXPO_PUBLIC_API_BASE_URL` et adapter la sauvegarde du PDF à l'application. Le champ `join_code` est facultatif : présent pour le propriétaire enseignant, absent côté élève. Ce changement de sécurité et le provisionnement enseignant contrôlé restent à valider avec Reda/Omar. Les listes renvoient des tableaux JSON. Dates ISO 8601 UTC. Niveaux A1–B2 ; langues FR/EN uniquement. `POST /sessions/{id}/end` est idempotent. Une session terminée ne reçoit plus de messages. Les demandes d'aide donnent trois chaînes ; la traduction utilise `word` et `target_lang`. Les quatre appels IA peuvent prendre du temps ; ne pas lancer des retries automatiques de mutations sans confirmer l'état de la session.

## Erreurs et limites
| HTTP | code | Action client |
|---|---|---|
| 401 | AUTH_INVALID_CREDENTIALS | se reconnecter |
| 403 | AUTH_FORBIDDEN | accès refusé |
| 404 | NOT_FOUND | vérifier la ressource |
| 409 | SESSION_ENDED | ouvrir le recap/historique |
| 422 | VALIDATION_ERROR | corriger les champs |
| 429 | LIMIT_REACHED | afficher la limite ; respecter Retry-After lorsqu'il existe |
| 503 | AGENT_UNAVAILABLE | proposer de réessayer, ne pas inventer de réponse/recap |

20 messages élève/session ; 5 sessions/élève/jour UTC ; 500 caractères/message. Aide 10/min et traduction 15/min par utilisateur (seuils à approuver). Après 503 au message ou à la fin, la session reste inchangée d'après les tests simulés ; le client doit consulter son état avant une nouvelle tentative.

## À fournir lors de la remise réelle
URL HTTPS accessible, origine CORS exacte, compte de test fictif créé de manière contrôlée, preuves n8n/Gemini via API (séparées), PostgreSQL 16, backup/restore et PR revue. La remise de ce candidat ne signifie pas que l'environnement réel est prêt.

## Lancement et contrôle côté Omar
1. Depuis `BACKEND_FINAL/backend`, installer et valider la base dédiée selon `BACKUP_RESTORE_GUIDE.md`, puis démarrer Uvicorn (commande dans README). Le port 8000 doit être disponible.
2. Dans le projet React, configurer `.env.local` avec `VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1` uniquement si le navigateur tourne sur la machine du serveur. Sur Expo, `EXPO_PUBLIC_API_BASE_URL` doit contenir une URL accessible au téléphone ; ne pas contourner TLS ou désactiver la sécurité du système.
3. Vérifier `/health`, `/docs`, puis les parcours étudiant/enseignant à partir de `API_DOCUMENTATION.md`. Pour le PDF Web, créer un blob depuis la réponse et le télécharger ; côté Expo, utiliser le mécanisme de fichier autorisé par l’application, jamais une clé IA.
4. Ne pas publier une URL partagée tant que le contrôle PostgreSQL, les deux fournisseurs live, le CORS exact, la sécurité HTTPS et la validation Reda n'ont pas abouti.

## Preuves fournisseurs à recueillir côté Backend
Lancer une instance propre par fournisseur, `LLM_FALLBACK_PROVIDER` vide, mêmes variables côté client et serveur. Capturer ses logs sans afficher les clés. Par exemple sur Linux (n8n) :
```bash
export LLM_PROVIDER=n8n LLM_FALLBACK_PROVIDER=''
set -o pipefail
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-proxy-headers --log-config scripts/logging.json 2>&1 | tee preuves/n8n-server.log
```
Dans un autre terminal configuré de manière identique :
```bash
python -m scripts.proof_api --confirm-test-db --provider n8n --output preuves/api-n8n.json
python -m scripts.verify_live_logs --provider n8n --proof preuves/api-n8n.json --log preuves/n8n-server.log --output preuves/metrics-n8n.json
```
Sur PowerShell, remplacer `export` par `$env:LLM_PROVIDER='n8n'; $env:LLM_FALLBACK_PROVIDER=''`, `python` par `.\.venv\Scripts\python.exe`, `tee` par `Tee-Object` ; utiliser un nouveau log pour Gemini, puis restaurer n8n + fallback gemini. Le test d'attribution des logs n'est pas une preuve autonome de connexion. En cas d'échec, joindre les statuts et logs expurgés à Anass. Ne pas provoquer une panne réelle en épuisant les quotas : les simulations de failover existent déjà.
