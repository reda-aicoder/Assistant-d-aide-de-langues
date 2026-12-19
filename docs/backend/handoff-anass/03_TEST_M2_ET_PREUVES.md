# Test commun M2 — parcours et preuves attendues

## Parcours élève (Web)

1. Créer un compte élève ou se connecter avec un compte de test fictif.
2. Rejoindre une classe via un code de test.
3. Choisir un scénario, une langue et un niveau.
4. Démarrer la session.
5. Envoyer plusieurs messages et vérifier les réponses du rôle IA.
6. Utiliser « Aide-moi » et vérifier 3 suggestions.
7. Traduire un mot.
8. Terminer la session et afficher le recap.
9. Vérifier historique / détail de session.

## Parcours enseignant (Web)

1. Connexion enseignant.
2. Création/consultation d'une classe de test.
3. Consultation des élèves et des devoirs.
4. Consultation du dashboard et des erreurs fréquentes.
5. Export du rapport PDF et ouverture du PDF.
6. Vérifier qu'un enseignant ne peut pas consulter la classe d'un autre enseignant.

## Preuves à conserver

| Preuve | Responsable | Format |
|---|---|---|
| URL et commande de démarrage API | Anfer | texte |
| URL et commande de démarrage Web | Omar | texte |
| Captures parcours élève | Omar | PNG |
| Captures dashboard et export PDF | Omar | PNG + PDF de test |
| Résultat health et routes critiques | Anfer | logs / captures |
| Session M2 (IDs fictifs) | Anfer + Omar + Anass | ID de session + capture |
| Logs IA sans contenu privé | Anass | journal expurgé |
| Résultat pytest backend | Anfer | sortie console |
| Résultat pytest tests/agent | Anass | sortie console |
| Liste des défauts et corrections | Reda + équipe | tableau |

## Critères de sortie M2

- Le parcours Web élève fonctionne du login au recap.
- Le parcours enseignant fonctionne du dashboard à l'export PDF.
- Les appels aux 4 fonctions IA sont réalisés par le backend.
- Les droits d'accès sont vérifiés (élève/propriétaire, enseignant/propriétaire).
- Les erreurs 401/403/404/409/422/429/503 suivent le contrat.
- Les logs contiennent `model`, `input_tokens`, `output_tokens`, `latency_ms`, `prompt_version` sans enregistrer les messages sensibles.
- Les défauts bloquants sont fermés ou explicitement acceptés par Reda.
- Le démarrage de l'application mobile est documenté ; le parcours mobile complet relève du jalon suivant selon le plan.

Ne pas cocher un critère sans test réellement exécuté.
