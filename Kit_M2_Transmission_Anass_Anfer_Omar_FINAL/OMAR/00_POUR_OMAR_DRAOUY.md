# Pour Omar Draouy — Frontend Web / Mobile

## Ce qu'Anass te fournit

- Ce kit M2 et le contrat commun API REST.
- Le contrat exact des 4 fonctions IA et les exemples JSON.
- Les modèles Gemini utilisés côté serveur et les limites de l'agent.
- L'état de tests IA communiqué et la validation pédagogique de 95,2 % confirmée par l'équipe pédagogique.
- Après génération de l'archive finale : le module `backend/app/agent/` est fourni à Anfer dans son sous-dossier, pas à intégrer directement dans le navigateur.

## Ce qu'il faut livrer / remettre à Anass et à l'équipe

1. URL locale du frontend Web et commande de lancement (`npm install`/`npm run dev`, ou commandes réelles du projet).
2. URL/variable de base API utilisée par le client partagé (`VITE_API_BASE_URL` ou nom réellement retenu) — sans token ni secret.
3. Chemin exact des dossiers `web/`, `mobile/`, `shared/` et nom de branche Git.
4. Client API partagé : fichiers, méthodes, gestion JWT, refresh/expiration si prévu, et format d'erreur.
5. Mapping écran → méthode HTTP → route → payload → réponse pour login, classe, scénarios, session, messages, help, translate, end, dashboard, report PDF.
6. Captures d'écran ou courte vidéo du parcours Web élève et enseignant.
7. Preuve que le chat affiche `reply`, que l'aide affiche trois suggestions, que la traduction affiche `translation`, et que le recap montre summary, strengths, tips et errors.
8. Résultat de l'ouverture/téléchargement du PDF enseignant.
9. Liste des problèmes UI/API, étapes de reproduction et statut de correction.
10. État du mobile Expo : commande de démarrage, navigation, stockage sécurisé du JWT, endpoints déjà reliés et tâches restantes.

## Règles d'intégration

- React et React Native n'appellent jamais Gemini directement : ils appellent l'API d'Anfer.
- Aucun `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, JWT de test ou mot de passe ne doit être commité ou envoyé dans ce ZIP.
- Le client doit traiter `401`, `403`, `409`, `422`, `429`, `503` sans plantage et afficher un message clair.
- Le bouton « Aide-moi » affiche exactement 3 suggestions.
- Le bouton traduction utilise la langue de la session comme `source_lang` et la langue cible choisie/définie par le produit.
- L'interface élève reste bienveillante : pas de note négative, de formulations humiliantes ni de corrections pendant le dialogue.
- L'enseignant ne voit que ses classes ; un élève ne voit que ses propres sessions.

## Ce qu'Anass attend pour avancer

- Endpoint API et URL réellement utilisés.
- Exemple capturé d'un appel frontend vers `POST /sessions/{id}/messages` et réponse affichée.
- Preuve des actions help, translate et end/recap.
- Captures dashboard et rapport PDF.
- Liste des changements nécessaires dans le module agent (à demander à Anass, ne pas éditer soi-même `backend/app/agent/`).
