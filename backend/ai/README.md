# Projet 9 — Partie IA (V5 trilingue)

Module conversationnel Python destiné à être appelé par le backend FastAPI d'Anfer. Il fournit les scénarios **français, anglais et arabe standard**, les niveaux CECRL A1–B2, la détection différée des erreurs, le bilan pédagogique, l'aide, la traduction et les ponts STT/TTS côté frontend.

## 1. Installation Python

Python 3.10+ recommandé.

```powershell
cd backend/ai
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Renseigne la nouvelle clé Gemini dans `backend/ai/.env`. Ne colle jamais la clé dans le code, les prompts ou Git. Le fichier `.env` est ignoré par Git.

## 2. Fournisseur LLM configurable

`services/llm.py` est le seul module qui importe les SDK des fournisseurs. Il expose :

```python
ask_llm(system_prompt, messages, json_mode=False) -> str
```

Les messages utilisent les rôles neutres `user` et `assistant`.

Configuration `.env` :

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
ANTHROPIC_API_KEY=
CLAUDE_MODEL=
LLM_MAX_OUTPUT_TOKENS=1200
CLAUDE_TEMPERATURE=0.3
```

**Modèle par défaut actualisé au 29 novembre 2026 :** `gemini-3.5-flash-lite`. Google indique que `gemini-2.5-flash` est déprécié, n'est plus sélectionnable dans AI Studio et sera routé à compter du 1er décembre 2026 vers Gemini 3.5 Flash-Lite. La fiche officielle du modèle 3.5 Flash-Lite indique un palier gratuit. Les limites de requêtes et l'accès effectif dépendent néanmoins du compte/projet AI Studio. Voir `docs/rapport_partie_IA_v5.md`.

Le Gemini 3.5 Flash-Lite n'est pas configuré avec `temperature`, `top_p` ou `top_k` : ces anciens paramètres de sampling sont dépréciés dans la migration Gemini 3.x. Le nombre maximal de tokens reste configurable. Pour Claude, renseigner une clé et un identifiant de modèle actuels dans `.env`, puis définir `LLM_PROVIDER=claude`. Aucun modèle Claude n'est codé en dur.

## 3. Corpus pédagogique trilingue

Les trois documents Word fournis par le responsable Contenu pédagogique sont archivés dans `docs/sources/` et importés dans `scenarios/` :

- `scenarios/fr/` : 8 scénarios français ;
- `scenarios/en/` : 8 scénarios anglais ;
- `scenarios/ar/` : 8 scénarios en arabe standard.

Chaque scénario contient les données de la fiche, les étapes, le prompt du scénario, les règles A1/A2/B1/B2, une ouverture par niveau, 8 tours de dialogue modèle, les corrections modèles et les points positifs modèles. Total : **24 scénarios × 4 niveaux × 8 tours**.

Les dialogues sont des exemples de style, jamais des textes à réciter. Les règles par niveau du document pédagogique priment sur les règles génériques. L'arabe source est l'arabe standard, pas la darija marocaine ; les locales vocales configurées sont `fr-FR`, `en-US` et `ar-SA`.

Pour réimporter un document Word, depuis `backend/ai/` :

```powershell
python importer_docx.py ../../docs/sources/Scenarios_longs_tous_niveaux.docx --langue fr
python importer_docx.py ../../docs/sources/Scenarios_English_all_levels.docx --langue en
python importer_docx.py ../../docs/sources/Scenarios_Arabic_all_levels.docx --langue ar
python valider_scenarios.py
```

## 4. API locale de l'agent

```python
from scenarios_utils import charger_scenario
from agent import nouvelle_conversation, tour, bilan, suggestions_aide, traduire_mot

sc = charger_scenario("restaurant", "fr")
historique = nouvelle_conversation(sc, "A1")
resultat = tour(sc, "A1", historique, "Je voudrais une table pour deux.")
# resultat : {"reponse": "...", "erreurs": [{"phrase", "correction", "categorie", "explication"}]}

# À la fin de session :
resultat_bilan = bilan(sc, "A1", erreurs_accumulees, messages_session)
# Un point positif + 3 erreurs maximum en A1/A2 ou 5 en B1/B2, sans note.

# Fonctions de l'interface :
trois_aides = suggestions_aide(sc, "A1", historique)
traduction = traduire_mot("table", "en", "fr")
```

La conversation ne corrige pas l'élève pendant l'échange. Les phrases d'erreur doivent être présentes intégralement dans le message du dernier tour. Le code applique les catégories officielles : `temps verbaux`, `accord`, `genre`, `article`, `préposition`, `pronom`, `subjonctif`, `mot inexact`, `registre`, `faux ami`.

Limites codées : 12 tours par session, 5 sessions par élève et par jour (contrôle local à remplacer/compléter côté backend), maximum 3 erreurs A1–A2 et 5 erreurs B1–B2. Un masque heuristique anonymise les noms déclarés, e-mails, téléphones, URL et quelques formes d'adresse évidentes ; ce n'est pas un filtre exhaustif. Le frontend et le backend doivent aussi éviter d'envoyer des données identifiantes.

## 5. JSON strict

`services/json_utils.py` enlève les fences Markdown, extrait le premier objet/tableau JSON, parse avec `try/except` et effectue une seule tentative de réparation en cas de JSON invalide. Les réponses sont ensuite validées avec Pydantic.

## 6. STT / TTS (voix)

### Application React Native / Expo

Le pont `frontend/voice/ExpoVoice.tsx` fournit :

- STT : `expo-ai-kit`, transcription locale depuis le microphone avec `streamTranscription` ;
- TTS : `expo-speech`, lecture de la réponse de l'agent ;
- locales configurées : `fr-FR`, `en-US`, `ar-SA`.

Depuis le projet Expo d'Omar :

```bash
npx expo install expo-ai-kit expo-speech
```

Fusionner dans `app.json` :

```json
{
  "expo": {
    "plugins": [["expo-ai-kit", { "speech": true }]]
  }
}
```

Un nouveau dev build/EAS build est nécessaire après l'ajout du plugin STT : Expo Go ne suffit pas pour la reconnaissance locale. Selon la documentation actuelle du paquet, STT nécessite iOS 26+ ou Android 12+ et une locale effectivement disponible sur le téléphone. `expo-speech` fonctionne sur Android, iOS et Web ; la voix dépend du système.

Le code frontend appelle la transcription, envoie le texte à la fonction API FastAPI décidée avec Anfer, puis lit `resultat.reponse` avec TTS. Le nom de route HTTP est volontairement laissé à l'équipe backend : aucune route non confirmée n'est inventée.

### Démonstrateur navigateur

Ouvrir `outils/test_voix.html` dans un navigateur Chromium compatible. Le STT navigateur est une démonstration de compatibilité, il n'est pas garanti sur tous les navigateurs ni toutes les langues. Le TTS utilise les voix disponibles localement. Ce démonstrateur n'appelle pas Gemini.

## 7. Tests sans réseau

Depuis `backend/ai/` :

```powershell
python -m compileall .
python valider_scenarios.py
python -m unittest discover -s tests -v
python test_niveaux.py --dry-run --toutes-langues
```

Ces commandes n'appellent aucun fournisseur. Le mode réel, à lancer uniquement avec une clé renouvelée :

```powershell
python agent.py restaurant A1 --langue fr
python agent.py restaurant A1 --langue en
python agent.py restaurant A1 --langue ar
python test_niveaux.py
```

`test_niveaux.py` utilise les corrections réellement présentes dans les dialogues source, crée des témoins positifs et un cas hors-scénario. `--tous` teste tous les scénarios/niveaux d'une langue ; `--toutes-langues` prépare/exécute les trois corpus. Le test applique 7 secondes de pause entre les appels. Ne jamais présenter les cas `dry-run` comme des résultats de performance.

## 8. Structure

- `agent.py` : conversation, prompts, Help, traduction et bilan ;
- `services/llm.py` : unique adaptateur Gemini / Claude ;
- `services/json_utils.py` : extraction et retry JSON ;
- `services/privacy.py` : masquage heuristique ;
- `sessions.py` : sessions, plafonds, erreurs et statistiques ;
- `scenarios_utils.py` : chargement/validation trilingue ;
- `importer_docx.py` : import des 3 documents Word ;
- `scenarios/fr|en|ar/` : 24 scénarios JSON ;
- `outils/` : éditeur JSON et démonstrateur vocal navigateur ;
- `../../frontend/voice/` : pont STT/TTS Expo ;
- `../../docs/` : référentiels, rapport technique et vérifications.
