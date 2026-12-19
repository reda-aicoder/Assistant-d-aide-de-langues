> **Document historique.** Pour la livraison du 11/12/2026, lire `../BACKEND_FINAL_REPORT.md` et `../backend/README.md` en priorité. Les anciens résultats ne sont pas les résultats de la version actuelle.

> Historique V2 : pour les commandes et décisions actuelles, voir V3_FINALISATION_M2.md.

# V2 — Réponse au rapport du 09/12/2026

## Corrections
- Inscription publique teacher refusée (403). Provisionnement local par opérateur autorisé : `python -m app.provision_teacher`. Reda doit valider ce choix ; Omar doit adapter son parcours enseignant. Aucun nouveau endpoint.
- Limites par fenêtre fixe de 60 secondes : inscription 10/IP ; connexion 20/IP et 5/email ; join 30/IP et 5/utilisateur. 429 et Retry-After. Compteurs mémoire bornés, un seul processus, réinitialisés au redémarrage. Protection distribuée via gateway nécessaire en production ; ne pas faire confiance aux en-têtes IP non validés. Les requêtes invalides avant validation Pydantic ne sont pas comptées par ces limites métier : limiter également au proxy.
- PostgreSQL lié à localhost ; mot de passe configuré via .env et DATABASE_URL cohérente. Pour une base existante, modifier le mot de passe du rôle séparément (Compose ne le change pas rétroactivement). Ne pas supprimer le volume pour résoudre ce problème.
- Modèles de réponse et OpenAPI régénérés. Le PDF reste réservé au propriétaire de classe. Aucun changement du module agent ni du seed. Arabe non implémenté, décision Reda/Karim requise.
- En production : HTTPS obligatoire au reverse proxy, origine CORS exacte fournie par Omar, secrets forts et distincts, DB privée accessible uniquement au service et opérateurs autorisés. Ne pas partager .env, logs bruts ou JWT. Réviser les comptes enseignants créés avant V2 et désactiver les comptes non autorisés avant toute exposition.
- Politique de rétention proposée, à valider : données élèves minimales, suppression des sessions/transcriptions/recaps à 90 jours après fin du pilote ; sauvegardes chiffrées à accès restreint, rotation 30 jours. Pas de suppression automatique implémentée. Informer les élèves et obtenir les autorisations nécessaires. Pas de noms/emails ajoutés volontairement aux prompts ; le texte libre peut néanmoins contenir des données personnelles, sensibiliser les utilisateurs. Ne pas utiliser de données réelles dans les preuves.

## Collecte locale (Windows)
Depuis backend, préparer .env et installer les dépendances. Utiliser une base de test dédiée, jamais la production.
1. `powershell -ExecutionPolicy Bypass -File scripts/collect.ps1`
2. `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --log-config scripts/logging.json` (un seul worker). Configurer LLM_PROVIDER=gemini et LLM_FALLBACK_PROVIDER vide ; clé locale uniquement. Pour les métriques agent, activer le logger app.agent.usage au niveau INFO via configuration logging ; vérifier les logs avant partage.
3. Dans un autre terminal : `python -m scripts.proof_api --confirm-test-db` (utilise la même DATABASE_URL que le serveur). Génère des exemples JSON réels de données fictives et les statuts/latences ; JWT masqué. Les appels IA en échec sont consignés séparément, sans prétendre qu'ils ont réussi.
4. `python -m pytest tests/agent/test_live.py -m live -v` ; conserver les statuts et raisons des skips/échecs. Examiner modèle, tokens et latence dans les logs agent expurgés. Si helper renvoie 503, transmettre le statut, modèle et erreur expurgée à Anass ; ne pas modifier son module sans accord.
5. `powershell -ExecutionPolicy Bypass -File scripts/backup_restore.ps1` : exercice de restauration dans une nouvelle base isolée ; ne pas utiliser des données élèves réelles. Le script ne constitue pas une politique de sauvegarde de production.
6. Vérifier le contrat avec Omar/Reda ; transmettre URL repo, branche, SHA et PR (cible dev seulement si confirmée). Fournir URL accessible à Omar dans l'environnement partagé, pas uniquement localhost.

## État des preuves
Tests automatisés locaux : voir tests-resultats.txt. PostgreSQL réel, Gemini réel, restauration et PR distante non exécutés dans cet environnement ; Docker/PostgreSQL et clé Gemini absents. Les exemples du document V1 sont illustratifs ; les preuves réelles seront générées localement. Health confirme uniquement le processus FastAPI. Le rapport ne doit pas être marqué validé avant ces vérifications.
