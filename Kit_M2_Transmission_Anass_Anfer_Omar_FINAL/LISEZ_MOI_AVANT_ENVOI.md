# Kit de transmission M2 — Projet 9

**Destinataires :** Karim Anfer (Backend/API), Omar Draouy (Frontend Web/Mobile), Reda Sebaa (chef de projet/QA).  
**Émetteur :** Anass Souadi — Backend / Agent IA.

## Contenu de cette archive prête à transmettre

- `COMMUN/` : PDF de coordination M2, plan officiel, contrat API REST, exemples JSON, procédure de test et sécurité.
- `ANFER/` : module IA actuel, tests IA, configuration d'exemple sans secrets, interface IA et checklist d'intégration Backend.
- `OMAR/` : consignes Frontend Web/Mobile et liste des livrables à remettre à Anass.
- `ANASS/` : état de la partie IA, résultats et liste de ce qu'Anass fournit / attend.

## Statut du code inclus

L'archive a été construite depuis la copie locale d'Anass sur la branche `feature/anass-ia-v5`. Les sources actives sont sous `ANFER/Code_IA/app/agent/` et les tests sous `ANFER/Tests_IA/tests/agent/`. `COMMUN/ETAT_GIT_LOCAL.txt` indique la branche et l'état Git observés au moment de la création.

Les résultats annoncés (82 tests passés / 4 ignorés, prompt 1.1.0, validation pédagogique confirmée à 95,2 %) sont les éléments communiqués par Anass. Anfer doit relancer les tests sur le code intégré ; l'équipe doit conserver les preuves d'intégration M2.

## Ce que cette archive ne contient volontairement pas

- Le fichier `backend/.env` réel, les clés API, mots de passe et JWT.
- L'implémentation FastAPI / PostgreSQL d'Anfer, si elle se trouve dans sa branche ou sa copie de travail.
- Le frontend React / mobile Expo d'Omar : ces dossiers appartiennent à Omar et doivent être livrés par sa branche/PR.

Cette archive transmet le module IA et les documents de coordination nécessaires. Elle ne représente pas un export complet de toute l'application.

## Règles de sécurité et d'intégration

1. Ne jamais partager `.env` réel, clé Gemini, mot de passe ou token.
2. Omar appelle uniquement l'API d'Anfer ; le navigateur et le mobile ne contactent jamais Gemini directement.
3. Anfer intègre le module IA côté Backend et mappe `AgentUnavailableError` vers HTTP 503 / `AGENT_UNAVAILABLE`.
4. Les routes, schémas, noms de champs, signatures et codes d'erreur du contrat commun ne changent pas sans accord de Reda.
5. Chaque membre livre sa branche / commit / Pull Request et les preuves de test.
