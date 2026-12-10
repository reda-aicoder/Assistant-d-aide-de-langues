# Sécurité et partage du kit

- Ne jamais partager `backend/.env`, une clé API Gemini, un mot de passe ou un token JWT.
- Partager uniquement `.env.example` avec valeurs secrètes vides.
- Ne pas inclure de données personnelles réelles d'élèves. Utiliser des comptes, noms, e-mails et textes fictifs pour M2.
- Ne pas appeler Gemini depuis React ou React Native. Toutes les requêtes passent par l'API backend.
- Ne pas copier le code d'Anfer dans `backend/app/agent/` ni modifier ce dossier sans coordination avec Anass.
- Ne pas modifier les routes, schémas ou codes d'erreur figés sans décision de Reda.
- Chaque membre garde la propriété de ses dossiers et ouvre une PR vers `dev`.
