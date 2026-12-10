# Exemples JSON de référence pour l'intégration

Les exemples ci-dessous reprennent les formats prévus dans le plan. Adapter uniquement avec accord de Reda si le backend implémenté diffère.

## Connexion

`POST /api/v1/auth/login`

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "name": "Sara",
    "email": "sara@example.test",
    "role": "student"
  }
}
```

## Démarrer une session

`POST /api/v1/sessions`

Request :

```json
{
  "scenario_id": "uuid",
  "level": "A2",
  "assignment_id": null
}
```

Response :

```json
{
  "session_id": "uuid",
  "opening_message": "Bonjour ! Bienvenue au restaurant...",
  "scenario": {
    "id": "uuid",
    "title": "Au restaurant",
    "language": "fr"
  }
}
```

## Envoyer un message

`POST /api/v1/sessions/{id}/messages`

Request : `{"text":"Je voudrais une pizza"}`

Response :

```json
{
  "reply": "Très bien ! Et comme boisson ?",
  "turn_index": 2,
  "flagged": false
}
```

## Aide-moi

`POST /api/v1/sessions/{id}/help`

```json
{
  "suggestions": [
    "Un jus, s'il vous plaît.",
    "De l'eau, merci.",
    "Je ne sais pas."
  ]
}
```

La réponse doit contenir exactement trois suggestions.

## Traduction

`POST /api/v1/sessions/{id}/translate`

Request : `{"word":"addition","target_lang":"en"}`

Response : `{"word":"addition","translation":"bill"}`

## Fin de session / récapitulatif

`POST /api/v1/sessions/{id}/end`

```json
{
  "session_id": "uuid",
  "summary": "Tu as commandé un repas complet...",
  "encouragement": "Bravo, tu as osé parler tout le long !",
  "strengths": ["Bon vocabulaire de la nourriture"],
  "tips": ["Révise le passé composé"],
  "errors": [
    {
      "type": "grammar",
      "category": "G_TENSE",
      "original": "hier je mange une pizza",
      "correction": "hier j'ai mangé une pizza",
      "explanation": "Pour une action finie dans le passé, on utilise le passé composé."
    }
  ]
}
```

## Dashboard enseignant

`GET /api/v1/classes/{id}/dashboard`

```json
{
  "class_id": "uuid",
  "students_count": 24,
  "sessions_count": 58,
  "active_students_7d": 17,
  "top_errors": [
    {
      "category": "G_TENSE",
      "label": "Choix du temps",
      "type": "grammar",
      "count": 41,
      "percent_students": 60.0
    }
  ],
  "students": [
    {
      "id": "uuid",
      "name": "Sara",
      "sessions": 3,
      "last_activity": "2026-12-10T14:02:00Z",
      "errors_per_session": 4.3,
      "struggling": true
    }
  ]
}
```
