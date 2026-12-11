# Projet 9 — Backend M2 (Karim Anfer)

Backend FastAPI / SQLAlchemy / PostgreSQL, module `app/agent` et données `seed` copiés sans changement du kit Anass. Contrat REST et exemples dans `../docs/`. Python 3.11+ recommandé. Ne pas copier les secrets sur Git.

## Installation Windows (PowerShell)
Depuis le dossier `backend` :
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```
Ouvrir `.env`, configurer POSTGRES_PASSWORD et DATABASE_URL avec le même mot de passe fort, et renseigner JWT_SECRET avec la valeur générée et GEMINI_API_KEY avec la clé privée fournie par l'équipe. Garder les modèles d'Anass ou les ajuster avec lui si indisponibles. Docker Desktop doit être démarré.
```powershell
docker compose up -d --wait
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
Sous Linux/macOS : `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements.txt`, `cp .env.example .env`, puis mêmes commandes Docker et `python -m ...`.

- Health : http://127.0.0.1:8000/api/v1/health (attendu : `{"status":"ok"}` ; vérifie le serveur, pas la DB ou Gemini).
- Swagger : http://127.0.0.1:8000/docs ; cliquer Authorize avec le JWT obtenu au login.
- OpenAPI : http://127.0.0.1:8000/openapi.json ; copie statique dans `../docs/openapi.json`.
- Omar : URL de base `http://127.0.0.1:8000/api/v1`. Sur téléphone physique utiliser IP LAN du PC et démarrer avec `--host 0.0.0.0` uniquement sur réseau de confiance. Configurer CORS_ORIGINS pour l'origine web réelle. Jamais de clé Gemini dans le client.

## Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
Les tests backend utilisent une base SQLite isolée et les quatre fonctions IA simulées (pas de facturation). Les tests agent originaux sont inclus. Les tests live nécessitent une configuration fournisseur valide ; voir `tests/agent/test_live.py` pour le déclenchement exact. Pour lancer le parcours réel : créer un enseignant fictif via `python -m app.provision_teacher` et un élève fictif via Swagger, créer/rejoindre une classe, choisir un scénario de seed, démarrer une session, envoyer un message, aide, traduction, fin, dashboard, PDF. Vérifier les logs sans contenu personnel. Tester aussi les erreurs et les accès. Ne pas utiliser de données de vrais mineurs.

## Livraison Git (depuis le dépôt partagé, après sauvegarde)
```sh
git status
git switch -c feature/anfer-backend-m2
# Copier et fusionner backend/ et docs/ avec le dépôt ; ne pas écraser le travail concurrent.
git add backend docs
git diff --cached --stat
git commit -m "Implement M2 FastAPI backend and integrate Anass agent"
git push -u origin feature/anfer-backend-m2
```
Créer la Pull Request vers la branche convenue par Reda, transmettre son lien à Omar/Anass. Aucune PR distante n'a été créée ici.

## Décisions à valider
- Contrat : 24 opérations HTTP sous /api/v1. Pour les formats non détaillés par les exemples communs, choix locaux documentés par les routes : listes JSON directes, inscription et créations HTTP 201, inscription retourne le même format que login. Tour index = nombre de messages élève acceptés (1 au premier). Fin idempotente. Dates attendues avec fuseau pour les devoirs. Une classe par élève (contrat au singulier), UTC pour les limites journalières. Scénarios personnalisés privés ou associés à une classe ; suppression logique ; snapshot de scénario à la création d'une session.
- Dashboard : session attribuée à la classe au démarrage ; seuil struggling = moyenne d'au moins 3 erreurs par session terminée, à valider ; libellés de taxonomie anglais d'origine (le champ label_fr du seed est en arabe). Pas de notes pédagogiques automatiques.
- Authentification : scrypt, JWT HS256 24 h, consentement obligatoire. Inscription enseignant refusée publiquement ; provisionnement contrôlé et rate limit pilote. En production exiger HTTPS, limitation distribuée, politiques de conservation/effacement, consentement légal vérifié et revue de sécurité. Docker exige un mot de passe configuré.
- Vérifié ici : tests automatisés SQLite, migration SQLite, seed idempotent (12 scénarios), health et génération OpenAPI. PostgreSQL réel, Gemini live, frontend, concurrence réelle et PR distante non vérifiés. Les réponses sans exemple contractuel nécessitent validation Omar/Reda. OpenAPI V2 décrit les entrées et les réponses typées.

## Mise à jour V2 (prioritaire sur les instructions V1)
Voir `../docs/V2_SECURITE_ET_PREUVES.md`. L'inscription enseignant publique est désormais refusée ; créer les enseignants via `python -m app.provision_teacher` après autorisation. Configurer POSTGRES_PASSWORD et DATABASE_URL avec le même mot de passe fort. Les scripts de preuve sont dans `scripts/`. Les comptes de démonstration de l'ancienne version doivent être revérifiés. Les limites de tentatives sont destinées au pilote mono-processus.
