# Contrat commun API REST — Projet 9

**Référence :** Plan de travail Anass Souadi, section 4.6 à 4.9.  
**Contrat figé :** ne pas modifier les routes, noms de champs, taxonomie ou signatures IA sans accord de Reda Sebaa.

## Conventions

- Préfixe : `/api/v1`.
- Corps et réponses : JSON en `snake_case`.
- Authentification : `Authorization: Bearer <jwt>` ; JWT valide 24 h selon le plan.
- Identifiants : UUID sous forme de chaînes.
- Dates : ISO 8601 UTC.
- Langues MVP : `fr` et `en`; niveaux : `A1`, `A2`, `B1`, `B2`.
- Les appels IA sont effectués par le backend uniquement. Aucune clé Gemini dans le navigateur ou l'application mobile.

## Routes prévues au contrat

| Méthode | Route | Accès | Rôle |
|---|---|---|---|
| GET | `/health` | public | Vérifier que l'API répond |
| POST | `/auth/register` | public | Créer un utilisateur (`name`, `email`, `password`, `role`, `consent_confirmed`) |
| POST | `/auth/login` | public | Retourner JWT et utilisateur |
| GET | `/auth/me` | connecté | Profil de l'utilisateur courant |
| POST | `/classes` | teacher | Créer une classe (`name`) et retourner `id`, `join_code` |
| GET | `/classes` | connecté | Classes de l'enseignant ou classe de l'élève |
| POST | `/classes/join` | student | Rejoindre avec `join_code` |
| GET | `/classes/{id}/students` | teacher propriétaire | Liste des élèves |
| GET | `/scenarios` | connecté | Liste filtrable (`language`, `class_id`) |
| POST | `/scenarios` | teacher | Créer un scénario personnalisé |
| PUT / DELETE | `/scenarios/{id}` | teacher propriétaire | Modifier / supprimer un scénario personnalisé |
| POST | `/classes/{id}/assignments` | teacher | Créer un devoir (`scenario_id`, `due_date`) |
| GET | `/classes/{id}/assignments` | membre de classe | Voir les devoirs de la classe |
| GET | `/me/assignments` | student | Devoirs de l'élève et statut |
| POST | `/sessions` | student | Démarrer (`scenario_id`, `level`, `assignment_id?`) |
| POST | `/sessions/{id}/messages` | student propriétaire | Envoyer un message et obtenir la réponse IA |
| POST | `/sessions/{id}/help` | student propriétaire | Obtenir exactement 3 suggestions |
| POST | `/sessions/{id}/translate` | student propriétaire | Traduire un mot (`word`, `target_lang`) |
| POST | `/sessions/{id}/end` | student propriétaire | Terminer la session et obtenir le recap |
| GET | `/sessions/{id}` | student propriétaire | Détail, transcription et recap |
| GET | `/me/sessions` | student | Historique de l'élève |
| GET | `/classes/{id}/dashboard` | teacher propriétaire | Statistiques et erreurs fréquentes |
| GET | `/classes/{id}/report.pdf` | teacher propriétaire | Export PDF du rapport |

## Codes d'erreur contractuels

| HTTP | Code | Usage |
|---:|---|---|
| 401 | `AUTH_INVALID_CREDENTIALS` | Identifiants incorrects, token absent/expiré |
| 403 | `AUTH_FORBIDDEN` | Rôle ou propriétaire incorrect |
| 404 | `NOT_FOUND` | Ressource absente |
| 409 | `SESSION_ENDED` | Message sur session terminée |
| 422 | `VALIDATION_ERROR` | Corps invalide |
| 429 | `LIMIT_REACHED` | Limite de tours/session ou sessions/jour |
| 503 | `AGENT_UNAVAILABLE` | IA indisponible |

Format d'erreur : `{"detail":"message lisible","code":"CODE"}`.

## Règles sécurité et limites

- 20 messages élève maximum par session ; 5 sessions par élève et par jour ; texte élève max 500 caractères.
- L'élève ne voit que ses propres sessions ; un enseignant n'accède qu'à ses propres classes.
- `agent_instruction` est visible uniquement par l'enseignant, jamais par l'élève.
- Collecte minimale des données des mineurs ; consentement requis selon le contrat.
- Le client Web/Mobile appelle le backend ; le backend seul appelle Gemini.
