> **Document historique.** Pour la livraison du 11/12/2026, lire `../BACKEND_FINAL_REPORT.md` et `../backend/README.md` en priorité. Les anciens résultats ne sont pas les résultats de la version actuelle.

# V4 — intégration n8n + Gemini

Base : archive V3 Anfer, dernière disponible ici (dépôt distant non vérifié). Code agent et tests Anass du nouveau kit fusionnés ; seed JSON identique, conservé. Aucun .env privé du kit copié. Routes et migrations V3 conservées.

## Windows — base fictive uniquement
Depuis backend :
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.setup_local
```
Renseigner dans .env privé le webhook autorisé et les éventuels en-têtes dédiés. Par défaut LLM_PROVIDER=n8n et LLM_FALLBACK_PROVIDER=gemini. Ne jamais partager ces valeurs. Si webhook absent, Gemini peut prendre le relais.
```powershell
powershell -ExecutionPolicy Bypass -File scripts/collect.ps1 -ConfirmTestDb
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --log-config scripts/logging.json
```
Pour une preuve isolée, mettre LLM_PROVIDER=n8n et LLM_FALLBACK_PROVIDER= (vide), redémarrer Uvicorn puis dans un autre terminal :
```powershell
.\.venv\Scripts\python.exe -m scripts.proof_api --confirm-test-db --provider n8n --output preuves/api-n8n.json
```
Recommencer avec LLM_PROVIDER=gemini, fallback vide et --provider gemini --output preuves/api-gemini.json. Contrôler les logs du serveur pour confirmer le fournisseur réellement utilisé. Restaurer ensuite la configuration n8n/Gemini. Tests live seulement avec accès autorisé ; test de latence <3 s hérité du kit, peut échouer selon réseau.

## État
112 tests passés, 4 live ignorés ; compilation OK ; 14 requêtes API locales avec fonctions IA simulées ; tests FastAPI de basculement simulé 429, refus 403 et succès n8n. Aucun appel réseau réel. PostgreSQL, backup/restore, webhook autorisé, Gemini, CORS/URL Omar, validation Reda et PR restent à fournir. Le score pédagogique 95,2 % du kit est une pré-évaluation IA non signée, pas une validation humaine. Les prix Gemini ne représentent pas le coût n8n.

Les documents V2/V3 sont historiques ; ce fichier prévaut pour la configuration fournisseurs et les résultats. Les changements de contrat V3 restent soumis à Reda.
