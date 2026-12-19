# Guide d'intégration Backend ↔ Frontend Web

## Contrat utilisé

Préfixe API : `/api/v1`  
Authentification : `Authorization: Bearer <access_token>`  
Format : JSON avec noms de champs `snake_case`.

| Fonction du frontend | Endpoint backend |
|---|---|
| Santé de l'API | `GET /health` |
| Inscription élève | `POST /auth/register` |
| Connexion | `POST /auth/login` |
| Session/profil courant | `GET /auth/me` |
| Liste des classes | `GET /classes` |
| Créer une classe | `POST /classes` |
| Rejoindre une classe | `POST /classes/join` |
| Élèves de la classe | `GET /classes/{id}/students` |
| Scénarios | `GET /scenarios?language=fr&class_id={id}` |
| Démarrer une session | `POST /sessions` |
| Envoyer un message | `POST /sessions/{id}/messages` |
| Suggestions | `POST /sessions/{id}/help` |
| Traduction | `POST /sessions/{id}/translate` |
| Terminer une session | `POST /sessions/{id}/end` |
| Dashboard classe | `GET /classes/{id}/dashboard` |
| Rapport | `GET /classes/{id}/report.pdf` |

## Corrections d'intégration importantes

1. **Scénarios :** les cartes codées en dur utilisaient plusieurs slugs qui ne correspondaient pas aux données du backend. Elles sont remplacées par la liste renvoyée par l'API. La session démarre avec l'`id` UUID renvoyé par l'API.
2. **Niveau minimum :** chaque scénario utilise `min_level`. Le niveau sélectionné est automatiquement remonté au minimum requis et les niveaux inférieurs sont désactivés.
3. **Code de classe :** le backend génère 16 caractères hexadécimaux. Le champ de saisie accepte maintenant 16 caractères (au lieu de 6).
4. **Comptes enseignants :** le backend refuse l'inscription publique avec le rôle `teacher`. Le formulaire web ne propose donc plus de créer un compte enseignant ; un compte enseignant est provisionné côté serveur par un opérateur autorisé.
5. **Persistance de connexion :** au rechargement de la page, le frontend vérifie le JWT avec `/auth/me`, recharge les classes et récupère le roster enseignant.
6. **Erreurs API :** le client traite les erreurs HTTP, supprime le token si l'API répond `401` et affiche un message explicite lorsque le backend n'est pas joignable.

## Paramètres d'environnement

- `VITE_API_URL` désigne l'origine FastAPI, sans `/api/v1` final.
- `VITE_USE_MOCK=false` doit rester désactivé pour utiliser le vrai backend.
- `CORS_ORIGINS` côté backend doit contenir l'origine exacte du navigateur, par exemple `http://localhost:5173`.
- Les variables et clés des fournisseurs IA restent dans le `.env` du backend uniquement.

## Limites de la livraison

La gestion des devoirs et la création de scénarios personnalisés sont disponibles dans le client API partagé, mais ne disposent pas encore d'écrans dédiés dans l'interface web actuelle. L'app mobile fournie reste une démo locale et n'est pas reliée à l'API.
