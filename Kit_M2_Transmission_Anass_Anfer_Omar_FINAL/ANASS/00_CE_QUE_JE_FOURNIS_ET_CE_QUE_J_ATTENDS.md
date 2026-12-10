# Anass — transmission et retours attendus

## Je fournis

- Module `backend/app/agent/` de la branche active (exporté par le script de ce kit).
- `backend/tests/agent/` correspondant au module.
- `.env.example` sans clés réelles et `LLM_PROVIDERS.md`.
- Contrat de l'agent et exemples JSON.
- Résultats : 82 tests unitaires passés / 4 ignorés (résultat local communiqué), prompt `1.1.0`, smoke test Gemini réussi, validation pédagogique confirmée à 95,2 %.
- Estimation Standard Paid configurée : 0,00592 USD / session type et 0,02960 USD / élève / jour (estimation, moyennes dialogue/helper provisoires).

## Je demande à Anfer

- Point d'entrée FastAPI, commande de lancement, URL et `/api/v1/health`.
- Routes réelles, schémas de requêtes/réponses, logs d'intégration.
- Confirmation et preuve de l'appel des quatre fonctions IA.
- Tests backend, migrations, seed et défauts à traiter.

## Je demande à Omar

- Branche et chemins frontend/shared/mobile.
- Client API et mapping complet des endpoints.
- URL et commande de lancement Web.
- Captures/vidéo du parcours élève + enseignant.
- Test help, translation, recap, dashboard et export PDF.
- État du mobile Expo et commandes de lancement.

## Je demande à Reda

- Confirmation du contrat API/agent inchangé.
- Suivi des PR vers `dev` et arbitrage de tout changement transversal.
- Validation du jalon M2 sur preuves d'exécution.
