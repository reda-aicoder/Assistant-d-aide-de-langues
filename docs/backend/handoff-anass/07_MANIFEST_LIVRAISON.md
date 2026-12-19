# Manifest de livraison — Agent IA n8n + Gemini

Date de préparation : 10 décembre 2026.

## Code
- Source : `ANFER/Code_IA/app/agent/`.
- Ajout principal : `n8n_client.py`.
- Modifications `client.py` : provider n8n, fallback conditionnel, métadonnées provider/model, mesures par provider, chargement `.env` depuis `backend/.env`.
- `smoke.py` affiche le fournisseur et le modèle réellement utilisés.
- `evals/__main__.py` expose la configuration provider/fallback et les compteurs par provider.

## Tests
- 82 tests existants de la base IA.
- 13 tests ajoutés autour de n8n et du fallback, dont le test simulé des quatre fonctions.
- Résultat exécuté : 99 passed, 4 skipped.
- Compilation : OK.
- Aucun test live n8n dans cette archive.

## Données et références
- 10 dialogues source et 20 sorties recap / fichiers CSV de revue.
- PDF de synthèse de validation Gemini ; page 23 indique une pré-évaluation Claude à valider par l'enseignant et une signature vide.
- Archive Backend V2 d'Anfer jointe en référence, non fusionnée et non considérée comme dernière version.
- 60 dialogues : non fournis dans cette livraison ; collecte future après stabilisation.

## Sécurité
- Aucun `.env` réel.
- Aucune clé API ni secret n8n.
- `N8N_WEBHOOK_URL` reste vide dans `.env.example` jusqu'à autorisation du propriétaire.
- Validation TLS conservée.
