# Projet 9 — version intégrée Backend + Frontend Web

Cette livraison réunit le backend FastAPI et le frontend React/Vite. Le frontend **web** est relié à l'API REST du backend (`/api/v1`). Le dossier `frontend/mobile` est conservé depuis l'archive fournie, mais reste une maquette mobile de démonstration indépendante : il n'est pas connecté au backend dans cette livraison.

## Démarrage rapide

### 1. Backend (FastAPI)

Prérequis : Python 3.11+ et PostgreSQL 16 (Docker Compose est fourni).

Depuis le dossier `backend` :

**Windows PowerShell :**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS / Linux :**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Configure `backend/.env` localement :

- `JWT_SECRET` : une valeur aléatoire longue (au moins 32 caractères).
- `DATABASE_URL` : connexion PostgreSQL vers le port réellement publié par Docker Compose (le fichier `docker-compose.yml` publie le port hôte **5433**).
- `POSTGRES_PASSWORD` : le même mot de passe que celui configuré pour PostgreSQL.
- `N8N_WEBHOOK_URL` et/ou la clé du fournisseur IA choisi (par défaut `LLM_PROVIDER=n8n`, fallback `gemini`).
- `CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173` si ces deux origines sont utilisées.

Démarre la base, puis applique les migrations et charge les scénarios :

```bash
docker compose up -d postgres
python -m alembic upgrade head
python -m app.seed
```

Lance l'API :

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

Vérification : `http://127.0.0.1:8000/api/v1/health` et documentation Swagger : `http://127.0.0.1:8000/docs`.

**Compte enseignant :** l'inscription publique crée uniquement des comptes élèves. Pour un compte enseignant, un opérateur autorisé doit exécuter `python -m app.provision_teacher` depuis `backend`, puis confirmer les autorisations requises. L'enseignant se connecte ensuite depuis le formulaire web normal.

### 2. Frontend Web (React + Vite)

Dans un autre terminal, depuis `frontend/web` :

**Windows PowerShell :**

```powershell
npm ci
Copy-Item .env.example .env
npm run dev
```

**macOS / Linux :**

```bash
npm ci
cp .env.example .env
npm run dev
```

Le fichier `frontend/web/.env` doit contenir :

```env
VITE_API_URL=http://127.0.0.1:8000
VITE_USE_MOCK=false
```

Ouvre l'adresse Vite affichée dans le terminal (par défaut `http://localhost:5173`). Le frontend envoie les requêtes à `http://127.0.0.1:8000/api/v1` et ajoute automatiquement le JWT après connexion.

## Parcours reliés

- Inscription élève, connexion, récupération du profil et restauration de la session après actualisation.
- Création de classe côté enseignant et adhésion élève avec le code de 16 caractères généré par le backend.
- Chargement dynamique des scénarios réels depuis `GET /scenarios` ; le frontend utilise l'UUID retourné par l'API, pas un identifiant fictif.
- Démarrage de session, messages IA, suggestions, traduction, clôture et récapitulatif.
- Liste des élèves, tableau de bord enseignant et export PDF.

Les clés IA restent exclusivement dans `backend/.env`. **Ne mets jamais de clé Gemini, Claude, Groq ou n8n dans le frontend.**

## À propos du mobile

Le dossier `frontend/mobile` est conservé sans changement pour préserver les fichiers de l'archive d'origine. Son `App.js` utilise encore un flux de démonstration local et n'appelle pas l'API. L'intégration effectuée ici concerne le frontend web.

## Vérification effectuée

- Backend : compilation Python réussie ; **134 tests passés**, 4 tests live ignorés (ils requièrent un accès réel aux fournisseurs externes).
- Vérifications HTTP locales sur SQLite de test : health, inscription, profil, liste des scénarios, création de classe enseignant, adhésion élève avec code 16 caractères, roster, dashboard et PDF.
- Frontend : les 14 fichiers JavaScript/JSX ont été analysés pour les erreurs de syntaxe. Le build Vite n'a pas pu être exécuté dans cet environnement, car les dépendances npm n'étaient pas disponibles en cache et le téléchargement du registre a expiré ; exécute `npm ci` puis `npm run build` sur ta machine.

Voir `docs/GUIDE_INTEGRATION.md` pour la synthèse des changements et les points d'attention.
