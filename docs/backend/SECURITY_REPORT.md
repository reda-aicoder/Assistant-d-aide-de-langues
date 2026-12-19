# Audit sécurité — Backend M2 / Anfer

Date : 11/12/2026. Périmètre : code et tests locaux de cette livraison. Ce document n'est ni un audit de pénétration exhaustif ni une homologation de production.

| Contrôle | État | Preuve / limite |
|---|---|---|
| JWT HS256, expiration 24 h, secret ≥32 caractères, algorithme explicite et claims requis | TERMINÉ (local) | Suite Backend : token invalide/expiré et droits. Secret réel à fournir localement. |
| Hash scrypt + sel aléatoire, comparaison hmac | TERMINÉ (local) | Test de login ; nouveau calcul scrypt également sur un compte inconnu pour réduire la différence temporelle. Ne garantit pas une latence réseau constante. |
| Rôles Student/Teacher et provisionnement | TERMINÉ (local) | Inscription enseignant publique refusée ; opérateur serveur contrôlé. Reda doit approuver le processus et auditer les anciens comptes. |
| IDOR classes, sessions, scénarios, rapports | TERMINÉ (local) | Tests croisés et parcours HTTP fictif, 403 attendus. |
| Entrées Pydantic, messages 500 caractères, SQLAlchemy et paramètres liés | TERMINÉ (local) | Tests de validation et limites ; ne pas traiter cela comme un pentest SQL. |
| Join code, entropie et collisions | TERMINÉ (local) | Code 16 hex, invisible aux élèves, contrainte unique, test collision. Rotation sur comptes/classes existants uniquement après accord Reda. |
| Limitation de tentatives et d'appels IA | TERMINÉ (pilote local) | 429 et Retry-After pour login/register/join/help/translate ; 20 messages/session, 5 sessions/jour. Compteurs mémoire, un seul processus ; pas de protection distribuée en production. Seuils help 10/min et translate 15/min à approuver. |
| CORS | PARTIELLE | Origines explicitement configurables, espaces nettoyés ; test preflight autorisé/refusé et exposition de Retry-After et Content-Disposition. Origines réelles d'Omar absentes. Aucun wildcard recommandé. |
| HTTPS et proxy | PARTIELLE | Exemple Caddy dans backend/deploy/, non déployé. Certificat/DNS et réseau de production à fournir. |
| Logs et secrets | TERMINÉ (local, périmètre testé) | Filtre d'erreurs fournisseur, métadonnées sûres ; aucun JWT/code/mot de passe dans JSON de preuve ; remplacement supplémentaire des secrets d'environnement dans le texte. Contrôle de motifs courants dans les fichiers livrés. Revue manuelle nécessaire pour les sorties live. |
| Indisponibilité IA et atomicité | TERMINÉ (simulations) | 11 tests ciblés, dont 503 et absence de faux recap. Aucun appel live réalisé. |
| Intégrité PostgreSQL et concurrence | PARTIELLE | Verrouillage de lignes déjà présent pour join/session/message/end ; suite PostgreSQL dédiée préparée mais non exécutée. Concurrence réelle, verrous et capacité à vérifier avant déploiement partagé. |
| Confidentialité et conservation | PARTIELLE | Tests exclusivement fictifs, rétention et consentement à faire valider ; aucun purgeur automatique ajouté. |

## Configuration du pilote
- Garder un seul worker Uvicorn ; port PostgreSQL lié à 127.0.0.1. Ne pas exposer le port DB. Les mots de passe de développement ne sont pas des secrets de production.
- Pour une instance publique, utiliser HTTPS via un reverse proxy approuvé. `deploy/Caddyfile.example` est un exemple non exécuté ; remplacer le domaine fictif par un domaine autorisé et vérifier certificats, accès réseau, journalisation et limite de requêtes au proxy. Ne pas exposer directement Uvicorn. Avec `--no-proxy-headers`, les requêtes proxifiées partagent l'IP proxy pour le limiteur ; n'autoriser les en-têtes proxy que depuis un proxy de confiance après validation de sa configuration.
- Le module IA d'Anass et son code TLS sont inchangés. Ne pas désactiver la validation TLS ; pas d'appel IA depuis React/Expo. Les logs CLI directs du module IA doivent être relus avant partage ; le filtre Backend n'est pas automatiquement installé par ces outils.
- Aucun secret dans le dépôt, les bundles, les exemples API ou le dossier de preuves. Garder `.env`, dumps et empreintes de sauvegarde locales. Ne jamais y introduire des données élèves réelles.
- Les décisions concernant schéma de classe sans join_code côté élève, provisionnement, limites IA, rétention, arabe et origines exactes restent soumises à Reda, Anass et Omar. Les modifications CORS et scrypt de cette livraison ne changent pas le contrat REST.

## Risques résiduels
Tests de charge, concurrence PostgreSQL, revue des dépendances/CVE à jour, rétention effective et protection multi-workers non réalisés. Les logs filtrés ne garantissent pas l'anonymisation de tout texte arbitraire. N'autoriser que des comptes fictifs lors de la collecte de preuves, et relire les fichiers avant partage.
