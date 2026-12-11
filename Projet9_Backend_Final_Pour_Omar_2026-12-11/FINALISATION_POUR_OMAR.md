# Projet 9 — Livraison finale Backend à Omar

## Verdict
Le Backend est prêt pour commencer l’intégration Frontend sur l’API locale : le contrat expose 24 opérations, la preuve locale couvre 36 requêtes et la revalidation automatisée donne 135 tests réussis et 4 tests live ignorés. Cela ne signifie pas que PostgreSQL, n8n/Gemini ou l’environnement partagé ont été validés en réel.

## Démarrage Windows PowerShell
Depuis `BACKEND_FINAL/backend` :

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.setup_local
docker compose up -d postgres
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-proxy-headers --log-config scripts/logging.json
```

`setup_local` crée un `.env` local et génère les secrets ; saisir la clé Gemini seulement si elle est autorisée et disponible. Compléter `N8N_WEBHOOK_URL` avec l’URL du workflow autorisé. Le template configure le PostgreSQL Compose sur `localhost:5433` (Compose mappe `5433:5432`). Vérifier que `DATABASE_URL` utilise bien ce port et le même mot de passe que `POSTGRES_PASSWORD`. Ne jamais mettre une clé IA dans React ou Expo.

## Vérifier l’API
- Base URL locale : `http://127.0.0.1:8000/api/v1`
- Swagger : `http://127.0.0.1:8000/docs`
- OpenAPI : `http://127.0.0.1:8000/openapi.json`
- Health : `http://127.0.0.1:8000/api/v1/health`
- Web : fournir à Anfer l’origine exacte (schéma + hôte + port) pour `CORS_ORIGINS`.
- Expo : `localhost` désigne le téléphone ; utiliser une URL accessible depuis le téléphone, idéalement HTTPS partagé après approbation.

## Travail restant avant validation officielle
1. Anfer exécute les migrations, contrôles PostgreSQL 16, persistance après redémarrage et backup/restore sur la base de test dédiée.
2. Anfer exécute les quatre fonctions via n8n puis Gemini avec accès autorisés, sans exposer les secrets dans les logs.
3. Omar fournit l’origine Web exacte et l’URL mobile/réseau ; CORS et les parcours Web/Expo sont vérifiés ensemble.
4. Reda valide les choix de sécurité et le parcours enseignant/étudiant.
5. Anfer intègre/pousse les changements depuis le dépôt Git réel et ouvre la PR approuvée. Ce ZIP ne contient pas `.git` ni de bundle Git.

## Limite des métriques IA
Le résumé de l’évaluation IA rapporte 10 dialogues, mais les exports bruts JSON/CSV de ce run ne sont pas inclus dans cette archive. Les métriques restent donc des résultats rapportés, pas une nouvelle évaluation recalculée dans cette livraison.
