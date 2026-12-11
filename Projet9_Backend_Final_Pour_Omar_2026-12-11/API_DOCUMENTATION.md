# Documentation API REST — Projet 9

**Source :** OpenAPI généré depuis FastAPI et 36 requêtes HTTP effectivement exécutées sur Uvicorn / SQLite avec agent réel et transport n8n simulé. Les exemples sont fictifs et expurgés, **pas** des réponses Gemini ou n8n live.

Base : `http://127.0.0.1:8000/api/v1` (uniquement sur la machine du serveur). Swagger `/docs`, OpenAPI `/openapi.json`. Authentification : `Authorization: Bearer <JWT>` sur les opérations protégées ; obtenir un nouveau jeton après expiration (24 h). `[REDACTED]` signifie une valeur à remplacer localement, jamais une valeur utilisable. `join_code` est absent côté élève. Les dates et UUID ci-dessous proviennent du test, utiliser ceux obtenus par votre propre session.

## Codes d’erreur

| HTTP | Code |
|---|---|
| 401 | AUTH_INVALID_CREDENTIALS |
| 403 | AUTH_FORBIDDEN |
| 404 | NOT_FOUND |
| 409 | SESSION_ENDED |
| 422 | VALIDATION_ERROR |
| 429 | LIMIT_REACHED |
| 503 | AGENT_UNAVAILABLE |

Format : `{"detail":"message lisible","code":"CODE"}`. Respecter `Retry-After` lorsqu’il est fourni. Ne jamais créer un recap côté Frontend en cas de 503.

## Opérations et exemples

### `GET /api/v1/health`

- Authentification : publique.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/health`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
{
  "status": "ok"
}
```

Aucune erreur métier spécifique documentée.

### `POST /api/v1/auth/register`

- Authentification : publique.
- Statut observé : **HTTP 201**.
- Exemple de chemin relatif : `/auth/register`.

Requête JSON :
```json
{
  "name": "Test étudiant",
  "email": "student-a40479a735@example.test",
  "password": "[REDACTED]",
  "role": "student",
  "consent_confirmed": true
}
```

Réponse JSON observée :
```json
{
  "access_token": "[REDACTED]",
  "token_type": "bearer",
  "user": {
    "id": "3f4321e2-d6a8-4efe-aecf-8bdd4c3c737e",
    "name": "Test étudiant",
    "email": "student-a40479a735@example.test",
    "role": "student"
  }
}
```

Erreurs documentées : HTTP 422, HTTP 403, HTTP 429.

### `POST /api/v1/auth/login`

- Authentification : publique.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/auth/login`.

Requête JSON :
```json
{
  "email": "teacher-a40479a735@example.test",
  "password": "[REDACTED]"
}
```

Réponse JSON observée :
```json
{
  "access_token": "[REDACTED]",
  "token_type": "bearer",
  "user": {
    "id": "5b553696-f24e-4ed7-a1ea-20e455cd3fc6",
    "name": "Test enseignant",
    "email": "teacher-a40479a735@example.test",
    "role": "teacher"
  }
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 429.

### `GET /api/v1/auth/me`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/auth/me`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
{
  "id": "3f4321e2-d6a8-4efe-aecf-8bdd4c3c737e",
  "name": "Test étudiant",
  "email": "student-a40479a735@example.test",
  "role": "student"
}
```

Erreurs documentées : HTTP 401.

### `GET /api/v1/classes`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/classes`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
[
  {
    "id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
    "name": "Classe test",
    "teacher_id": "5b553696-f24e-4ed7-a1ea-20e455cd3fc6"
  }
]
```

Pour un enseignant propriétaire, le code de participation est retourné et expurgé ici.
```json
[
  {
    "id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
    "name": "Classe test",
    "teacher_id": "5b553696-f24e-4ed7-a1ea-20e455cd3fc6",
    "join_code": "[REDACTED]"
  }
]
```

Erreurs documentées : HTTP 401.

### `POST /api/v1/classes`

- Authentification : JWT requis.
- Statut observé : **HTTP 201**.
- Exemple de chemin relatif : `/classes`.

Requête JSON :
```json
{
  "name": "Classe test"
}
```

Réponse JSON observée :
```json
{
  "id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
  "name": "Classe test",
  "teacher_id": "5b553696-f24e-4ed7-a1ea-20e455cd3fc6",
  "join_code": "[REDACTED]"
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403.

### `POST /api/v1/classes/join`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/classes/join`.

Requête JSON :
```json
{
  "join_code": "[REDACTED]"
}
```

Réponse JSON observée :
```json
{
  "id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
  "name": "Classe test",
  "teacher_id": "5b553696-f24e-4ed7-a1ea-20e455cd3fc6"
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404, HTTP 429.

### `GET /api/v1/classes/{id}/students`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/classes/21dd9c84-cdce-4f72-a7b2-9c3dce54848d/students`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
[
  {
    "id": "3f4321e2-d6a8-4efe-aecf-8bdd4c3c737e",
    "name": "Test étudiant"
  }
]
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `GET /api/v1/scenarios`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/scenarios?language=fr`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
[
  {
    "id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51",
    "title": "Au restaurant",
    "language": "fr",
    "class_id": null,
    "slug": "restaurant-fr",
    "min_level": "A1",
    "description": "L’élève est client dans un restaurant et souhaite commander un repas.",
    "opening_message": "Bonjour ! Bienvenue. Vous souhaitez une table pour combien de personnes ?",
    "vocabulary": [
      "une table",
      "le menu",
      "un plat",
      "une entrée",
      "un plat principal",
      "un dessert",
      "une boisson",
      "de l’eau",
      "sans",
      "avec",
      "commander",
      "l’addition"
    ]
  },
  {
    "id": "69f9129e-0c5d-57ce-acf0-8b1737e508e4",
    "title": "À l’hôpital",
    "language": "fr",
    "class_id": null,
    "slug": "hopital-fr",
    "min_level": "A2",
    "description": "L’élève consulte un professionnel de santé pour expliquer un problème simple.",
    "opening_message": "Bonjour. Que puis-je faire pour vous aujourd’hui ?",
    "vocabulary": [
      "un rendez-vous",
      "un symptôme",
      "une douleur",
      "la tête",
      "le ventre",
      "depuis hier",
      "avoir mal",
      "la fièvre",
      "une ordonnance",
      "un examen",
      "se reposer",
      "une pharmacie"
    ]
  },
  {
    "id": "68dd0c48-27f1-5406-8992-512a3c53e35e",
    "title": "Entretien d’embauche",
    "language": "fr",
    "class_id": null,
    "slug": "entretien-embauche-fr",
    "min_level": "B1",
    "description": "L’élève passe un entretien pour un emploi fictif et sans données personnelles.",
    "opening_message": "Bonjour, merci d’être venu. Pour commencer, pouvez-vous vous présenter ?",
    "vocabulary": [
      "un poste",
      "une candidature",
      "une compétence",
      "une expérience",
      "une équipe",
      "une responsabilité",
      "un objectif",
      "ponctuel",
      "organisé",
      "motivé",
      "un entretien",
      "une disponibilité"
    ]
  },
  {
    "id": "7089946e-7681-5a52-8f97-146c1612bf6f",
    "title": "Préparer un voyage",
    "language": "fr",
    "class_id": null,
    "slug": "voyage-fr",
    "min_level": "A2",
    "description": "L’élève organise un déplacement et demande des informations pratiques.",
    "opening_message": "Bonjour ! Où souhaitez-vous aller et à quelle date ?",
    "vocabulary": [
      "une destination",
      "un billet",
      "un aller-retour",
      "un départ",
      "une arrivée",
      "un horaire",
      "une réservation",
      "les bagages",
      "un passeport",
      "un tarif",
      "un quai",
      "confirmer"
    ]
  },
  {
    "id": "67dedadc-8c42-56ce-b72b-f3dad662989b",
    "title": "Au magasin",
    "language": "fr",
    "class_id": null,
    "slug": "magasin-fr",
    "min_level": "A1",
    "description": "L’élève achète un article dans un magasin.",
    "opening_message": "Bonjour ! Je peux vous aider ?",
    "vocabulary": [
      "un magasin",
      "un prix",
      "une taille",
      "une couleur",
      "essayer",
      "acheter",
      "payer",
      "une carte",
      "en espèces",
      "un reçu"
    ]
  },
  {
    "id": "e62ca689-173a-584b-8a3b-224b2ca63982",
    "title": "Dans les transports en commun",
    "language": "fr",
    "class_id": null,
    "slug": "transports-fr",
    "min_level": "A2",
    "description": "L’élève demande comment utiliser les transports dans une ville fictive.",
    "opening_message": "Bonjour ! Vous cherchez un itinéraire ?",
    "vocabulary": [
      "un bus",
      "un tramway",
      "un métro",
      "un ticket",
      "un arrêt",
      "une station",
      "un horaire",
      "un trajet",
      "changer",
      "descendre"
    ]
  },
  {
    "id": "9555eb44-1808-425c-9336-a346b3aa3475",
    "title": "Scénario test modifié",
    "language": "fr",
    "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
    "min_level": "A1",
    "description": "Test fictif",
    "opening_message": "Bonjour !",
    "vocabulary": [
      "café"
    ]
  }
]
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `POST /api/v1/scenarios`

- Authentification : JWT requis.
- Statut observé : **HTTP 201**.
- Exemple de chemin relatif : `/scenarios`.

Requête JSON :
```json
{
  "title": "Scénario test",
  "language": "fr",
  "min_level": "A1",
  "description": "Test fictif",
  "agent_instruction": "[REDACTED]",
  "opening_message": "Bonjour !",
  "vocabulary": [
    "café"
  ],
  "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d"
}
```

Réponse JSON observée :
```json
{
  "id": "9555eb44-1808-425c-9336-a346b3aa3475",
  "title": "Scénario test",
  "language": "fr",
  "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
  "agent_instruction": "[REDACTED]",
  "min_level": "A1",
  "description": "Test fictif",
  "opening_message": "Bonjour !",
  "vocabulary": [
    "café"
  ]
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `PUT /api/v1/scenarios/{id}`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/scenarios/9555eb44-1808-425c-9336-a346b3aa3475`.

Requête JSON :
```json
{
  "title": "Scénario test modifié",
  "language": "fr",
  "min_level": "A1",
  "description": "Test fictif",
  "agent_instruction": "[REDACTED]",
  "opening_message": "Bonjour !",
  "vocabulary": [
    "café"
  ],
  "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d"
}
```

Réponse JSON observée :
```json
{
  "id": "9555eb44-1808-425c-9336-a346b3aa3475",
  "title": "Scénario test modifié",
  "language": "fr",
  "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
  "agent_instruction": "[REDACTED]",
  "min_level": "A1",
  "description": "Test fictif",
  "opening_message": "Bonjour !",
  "vocabulary": [
    "café"
  ]
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `DELETE /api/v1/scenarios/{id}`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/scenarios/9555eb44-1808-425c-9336-a346b3aa3475`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
{
  "deleted": true
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `POST /api/v1/classes/{id}/assignments`

- Authentification : JWT requis.
- Statut observé : **HTTP 201**.
- Exemple de chemin relatif : `/classes/21dd9c84-cdce-4f72-a7b2-9c3dce54848d/assignments`.

Requête JSON :
```json
{
  "scenario_id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51",
  "due_date": "2027-01-10T18:23:27.504993+00:00"
}
```

Réponse JSON observée :
```json
{
  "id": "98911db8-1cdc-41ee-9d06-4b043a616dd3",
  "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
  "scenario_id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51",
  "due_date": "2027-01-10T18:23:27.504993Z"
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `GET /api/v1/classes/{id}/assignments`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/classes/21dd9c84-cdce-4f72-a7b2-9c3dce54848d/assignments`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
[
  {
    "id": "98911db8-1cdc-41ee-9d06-4b043a616dd3",
    "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
    "scenario_id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51",
    "due_date": "2027-01-10T18:23:27.504993Z"
  }
]
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `GET /api/v1/me/assignments`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/me/assignments`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
[
  {
    "id": "98911db8-1cdc-41ee-9d06-4b043a616dd3",
    "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
    "scenario_id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51",
    "due_date": "2027-01-10T18:23:27.504993Z",
    "status": "pending"
  }
]
```

Erreurs documentées : HTTP 401, HTTP 403.

### `POST /api/v1/sessions`

- Authentification : JWT requis.
- Statut observé : **HTTP 201**.
- Exemple de chemin relatif : `/sessions`.

Requête JSON :
```json
{
  "scenario_id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51",
  "level": "A1",
  "assignment_id": "98911db8-1cdc-41ee-9d06-4b043a616dd3"
}
```

Réponse JSON observée :
```json
{
  "session_id": "17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8",
  "opening_message": "Bonjour ! Bienvenue. Vous souhaitez une table pour combien de personnes ?",
  "scenario": {
    "title": "Au restaurant",
    "language": "fr",
    "id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51"
  }
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404, HTTP 429.

### `POST /api/v1/sessions/{id}/messages`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/sessions/17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8/messages`.

Requête JSON :
```json
{
  "text": "je prendre un café"
}
```

Réponse JSON observée :
```json
{
  "reply": "Bonjour ! Quel café souhaitez-vous ?",
  "turn_index": 1,
  "flagged": false
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404, HTTP 409, HTTP 429, HTTP 503.

### `POST /api/v1/sessions/{id}/help`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/sessions/17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8/help`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
{
  "suggestions": [
    "Un café, merci.",
    "Je voudrais un thé.",
    "De l’eau, s’il vous plaît."
  ]
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404, HTTP 409, HTTP 429, HTTP 503.

### `POST /api/v1/sessions/{id}/translate`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/sessions/17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8/translate`.

Requête JSON :
```json
{
  "word": "rapidement",
  "target_lang": "en"
}
```

Réponse JSON observée :
```json
{
  "word": "rapidement",
  "translation": "quickly"
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404, HTTP 409, HTTP 429, HTTP 503.

### `POST /api/v1/sessions/{id}/end`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/sessions/17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8/end`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
{
  "summary": "Exercice fictif de conversation.",
  "encouragement": "Bravo !",
  "strengths": [
    "Salutation"
  ],
  "tips": [
    "Pratiquer la conjugaison."
  ],
  "errors": [
    {
      "type": "grammar",
      "category": "G_CONJ",
      "original": "je prendre un café",
      "correction": "je prends un café",
      "explanation": "Avec je, on dit prends."
    }
  ],
  "session_id": "17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8"
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404, HTTP 503.

### `GET /api/v1/sessions/{id}`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/sessions/17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
{
  "id": "17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8",
  "session_id": "17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8",
  "scenario_id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51",
  "scenario": {
    "slug": "restaurant-fr",
    "title": "Au restaurant",
    "language": "fr",
    "min_level": "A1",
    "description": "L’élève est client dans un restaurant et souhaite commander un repas.",
    "opening_message": "Bonjour ! Bienvenue. Vous souhaitez une table pour combien de personnes ?",
    "vocabulary": [
      "une table",
      "le menu",
      "un plat",
      "une entrée",
      "un plat principal",
      "un dessert",
      "une boisson",
      "de l’eau",
      "sans",
      "avec",
      "commander",
      "l’addition"
    ]
  },
  "level": "A1",
  "assignment_id": "98911db8-1cdc-41ee-9d06-4b043a616dd3",
  "history": [
    {
      "role": "agent",
      "text": "Bonjour ! Bienvenue. Vous souhaitez une table pour combien de personnes ?"
    },
    {
      "role": "student",
      "text": "je prendre un café"
    },
    {
      "role": "agent",
      "text": "Bonjour ! Quel café souhaitez-vous ?",
      "flagged": false
    }
  ],
  "transcript": [
    {
      "role": "agent",
      "text": "Bonjour ! Bienvenue. Vous souhaitez une table pour combien de personnes ?"
    },
    {
      "role": "student",
      "text": "je prendre un café"
    },
    {
      "role": "agent",
      "text": "Bonjour ! Quel café souhaitez-vous ?",
      "flagged": false
    }
  ],
  "recap": {
    "summary": "Exercice fictif de conversation.",
    "encouragement": "Bravo !",
    "strengths": [
      "Salutation"
    ],
    "tips": [
      "Pratiquer la conjugaison."
    ],
    "errors": [
      {
        "type": "grammar",
        "category": "G_CONJ",
        "original": "je prendre un café",
        "correction": "je prends un café",
        "explanation": "Avec je, on dit prends."
      }
    ]
  },
  "created_at": "2026-12-11T18:23:27.523872Z",
  "ended_at": "2026-12-11T18:23:27.544737Z",
  "status": "ended"
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `GET /api/v1/me/sessions`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/me/sessions`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
[
  {
    "id": "17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8",
    "session_id": "17af7ac1-e982-43ea-bfcc-ae6c8b8c56d8",
    "scenario_id": "0b702b6b-9e75-5aa1-bac2-8a04208b4d51",
    "scenario": {
      "slug": "restaurant-fr",
      "title": "Au restaurant",
      "language": "fr",
      "min_level": "A1",
      "description": "L’élève est client dans un restaurant et souhaite commander un repas.",
      "opening_message": "Bonjour ! Bienvenue. Vous souhaitez une table pour combien de personnes ?",
      "vocabulary": [
        "une table",
        "le menu",
        "un plat",
        "une entrée",
        "un plat principal",
        "un dessert",
        "une boisson",
        "de l’eau",
        "sans",
        "avec",
        "commander",
        "l’addition"
      ]
    },
    "level": "A1",
    "assignment_id": "98911db8-1cdc-41ee-9d06-4b043a616dd3",
    "history": [
      {
        "role": "agent",
        "text": "Bonjour ! Bienvenue. Vous souhaitez une table pour combien de personnes ?"
      },
      {
        "role": "student",
        "text": "je prendre un café"
      },
      {
        "role": "agent",
        "text": "Bonjour ! Quel café souhaitez-vous ?",
        "flagged": false
      }
    ],
    "transcript": [
      {
        "role": "agent",
        "text": "Bonjour ! Bienvenue. Vous souhaitez une table pour combien de personnes ?"
      },
      {
        "role": "student",
        "text": "je prendre un café"
      },
      {
        "role": "agent",
        "text": "Bonjour ! Quel café souhaitez-vous ?",
        "flagged": false
      }
    ],
    "recap": {
      "summary": "Exercice fictif de conversation.",
      "encouragement": "Bravo !",
      "strengths": [
        "Salutation"
      ],
      "tips": [
        "Pratiquer la conjugaison."
      ],
      "errors": [
        {
          "type": "grammar",
          "category": "G_CONJ",
          "original": "je prendre un café",
          "correction": "je prends un café",
          "explanation": "Avec je, on dit prends."
        }
      ]
    },
    "created_at": "2026-12-11T18:23:27.523872Z",
    "ended_at": "2026-12-11T18:23:27.544737Z",
    "status": "ended"
  }
]
```

Erreurs documentées : HTTP 401, HTTP 403.

### `GET /api/v1/classes/{id}/dashboard`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/classes/21dd9c84-cdce-4f72-a7b2-9c3dce54848d/dashboard`.

Aucun corps JSON nécessaire.

Réponse JSON observée :
```json
{
  "class_id": "21dd9c84-cdce-4f72-a7b2-9c3dce54848d",
  "students_count": 1,
  "sessions_count": 1,
  "active_students_7d": 1,
  "students": [
    {
      "id": "3f4321e2-d6a8-4efe-aecf-8bdd4c3c737e",
      "name": "Test étudiant",
      "sessions": 1,
      "last_activity": "2026-12-11T18:23:27.523872Z",
      "errors_per_session": 1.0,
      "struggling": false
    }
  ],
  "top_errors": [
    {
      "category": "G_CONJ",
      "label": "Verb conjugation",
      "type": "grammar",
      "count": 1,
      "percent_students": 100.0
    }
  ]
}
```

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.

### `GET /api/v1/classes/{id}/report.pdf`

- Authentification : JWT requis.
- Statut observé : **HTTP 200**.
- Exemple de chemin relatif : `/classes/21dd9c84-cdce-4f72-a7b2-9c3dce54848d/report.pdf`.

Aucun corps JSON nécessaire.

Réponse binaire `application/pdf` ; `Content-Disposition: attachment; filename="rapport.pdf"`. Le fichier `PROOFS/api-local.pdf` a été généré et inspecté.

Erreurs documentées : HTTP 422, HTTP 401, HTTP 403, HTTP 404.
