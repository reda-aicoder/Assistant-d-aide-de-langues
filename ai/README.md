# Projet 9 â€” Partie IA (V5 trilingue)

Module conversationnel Python destinÃ© Ã  Ãªtre appelÃ© par le backend FastAPI d'Anfer. Il fournit les scÃ©narios **franÃ§ais, anglais et arabe standard**, les niveaux CECRL A1â€“B2, la dÃ©tection diffÃ©rÃ©e des erreurs, le bilan pÃ©dagogique, l'aide, la traduction et les ponts STT/TTS cÃ´tÃ© frontend.

## 1. Installation Python

Python 3.10+ recommandÃ©.

```powershell
cd ai
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Renseigne la nouvelle clÃ© Gemini dans `ai/.env`. Ne colle jamais la clÃ© dans le code, les prompts ou Git. Le fichier `.env` est ignorÃ© par Git.

## 2. Fournisseur LLM configurable

`services/llm.py` est le seul module qui importe les SDK des fournisseurs. Il expose :

```python
ask_llm(system_prompt, messages, json_mode=False) -> str
```

Les messages utilisent les rÃ´les neutres `user` et `assistant`.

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

**ModÃ¨le par dÃ©faut actualisÃ© au 29 novembre 2026 :** `gemini-3.5-flash-lite`. Google indique que `gemini-2.5-flash` est dÃ©prÃ©ciÃ©, n'est plus sÃ©lectionnable dans AI Studio et sera routÃ© Ã  compter du 1er dÃ©cembre 2026 vers Gemini 3.5 Flash-Lite. La fiche officielle du modÃ¨le 3.5 Flash-Lite indique un palier gratuit. Les limites de requÃªtes et l'accÃ¨s effectif dÃ©pendent nÃ©anmoins du compte/projet AI Studio. Voir `docs/rapport_partie_IA_v5.md`.

Le Gemini 3.5 Flash-Lite n'est pas configurÃ© avec `temperature`, `top_p` ou `top_k` : ces anciens paramÃ¨tres de sampling sont dÃ©prÃ©ciÃ©s dans la migration Gemini 3.x. Le nombre maximal de tokens reste configurable. Pour Claude, renseigner une clÃ© et un identifiant de modÃ¨le actuels dans `.env`, puis dÃ©finir `LLM_PROVIDER=claude`. Aucun modÃ¨le Claude n'est codÃ© en dur.

## 3. Corpus pÃ©dagogique trilingue

Les trois documents Word fournis par le responsable Contenu pÃ©dagogique sont archivÃ©s dans `docs/sources/` et importÃ©s dans `scenarios/` :

- `scenarios/fr/` : 8 scÃ©narios franÃ§ais ;
- `scenarios/en/` : 8 scÃ©narios anglais ;
- `scenarios/ar/` : 8 scÃ©narios en arabe standard.

Chaque scÃ©nario contient les donnÃ©es de la fiche, les Ã©tapes, le prompt du scÃ©nario, les rÃ¨gles A1/A2/B1/B2, une ouverture par niveau, 8 tours de dialogue modÃ¨le, les corrections modÃ¨les et les points positifs modÃ¨les. Total : **24 scÃ©narios Ã— 4 niveaux Ã— 8 tours**.

Les dialogues sont des exemples de style, jamais des textes Ã  rÃ©citer. Les rÃ¨gles par niveau du document pÃ©dagogique priment sur les rÃ¨gles gÃ©nÃ©riques. L'arabe source est l'arabe standard, pas la darija marocaine ; les locales vocales configurÃ©es sont `fr-FR`, `en-US` et `ar-SA`.

Pour rÃ©importer un document Word, depuis `backend/ai/` :

```powershell
python importer_docx.py docs/sources/Scenarios_longs_tous_niveaux.docx --langue fr
python importer_docx.py docs/sources/Scenarios_English_all_levels.docx --langue en
python importer_docx.py docs/sources/Scenarios_Arabic_all_levels.docx --langue ar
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

# Ã€ la fin de session :
resultat_bilan = bilan(sc, "A1", erreurs_accumulees, messages_session)
# Un point positif + 3 erreurs maximum en A1/A2 ou 5 en B1/B2, sans note.

# Fonctions de l'interface :
trois_aides = suggestions_aide(sc, "A1", historique)
traduction = traduire_mot("table", "en", "fr")
```

La conversation ne corrige pas l'Ã©lÃ¨ve pendant l'Ã©change. Les phrases d'erreur doivent Ãªtre prÃ©sentes intÃ©gralement dans le message du dernier tour. Le code applique les catÃ©gories officielles : `temps verbaux`, `accord`, `genre`, `article`, `prÃ©position`, `pronom`, `subjonctif`, `mot inexact`, `registre`, `faux ami`.

Limites codÃ©es : 12 tours par session, 5 sessions par Ã©lÃ¨ve et par jour (contrÃ´le local Ã  remplacer/complÃ©ter cÃ´tÃ© backend), maximum 3 erreurs A1â€“A2 et 5 erreurs B1â€“B2. Un masque heuristique anonymise les noms dÃ©clarÃ©s, e-mails, tÃ©lÃ©phones, URL et quelques formes d'adresse Ã©videntes ; ce n'est pas un filtre exhaustif. Le frontend et le backend doivent aussi Ã©viter d'envoyer des donnÃ©es identifiantes.

## 5. JSON strict

`services/json_utils.py` enlÃ¨ve les fences Markdown, extrait le premier objet/tableau JSON, parse avec `try/except` et effectue une seule tentative de rÃ©paration en cas de JSON invalide. Les rÃ©ponses sont ensuite validÃ©es avec Pydantic.

## 6. STT / TTS (voix)

### Application React Native / Expo

Le pont `frontend/voice/ExpoVoice.tsx` fournit :

- STT : `expo-ai-kit`, transcription locale depuis le microphone avec `streamTranscription` ;
- TTS : `expo-speech`, lecture de la rÃ©ponse de l'agent ;
- locales configurÃ©es : `fr-FR`, `en-US`, `ar-SA`.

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

Un nouveau dev build/EAS build est nÃ©cessaire aprÃ¨s l'ajout du plugin STT : Expo Go ne suffit pas pour la reconnaissance locale. Selon la documentation actuelle du paquet, STT nÃ©cessite iOS 26+ ou Android 12+ et une locale effectivement disponible sur le tÃ©lÃ©phone. `expo-speech` fonctionne sur Android, iOS et Web ; la voix dÃ©pend du systÃ¨me.

Le code frontend appelle la transcription, envoie le texte Ã  la fonction API FastAPI dÃ©cidÃ©e avec Anfer, puis lit `resultat.reponse` avec TTS. Le nom de route HTTP est volontairement laissÃ© Ã  l'Ã©quipe backend : aucune route non confirmÃ©e n'est inventÃ©e.

### DÃ©monstrateur navigateur

Ouvrir `outils/test_voix.html` dans un navigateur Chromium compatible. Le STT navigateur est une dÃ©monstration de compatibilitÃ©, il n'est pas garanti sur tous les navigateurs ni toutes les langues. Le TTS utilise les voix disponibles localement. Ce dÃ©monstrateur n'appelle pas Gemini.

## 7. Tests sans rÃ©seau

Depuis `backend/ai/` :

```powershell
python -m compileall .
python valider_scenarios.py
python -m unittest discover -s tests -v
python test_niveaux.py --dry-run --toutes-langues
```

Ces commandes n'appellent aucun fournisseur. Le mode rÃ©el, Ã  lancer uniquement avec une clÃ© renouvelÃ©e :

```powershell
python agent.py restaurant A1 --langue fr
python agent.py restaurant A1 --langue en
python agent.py restaurant A1 --langue ar
python test_niveaux.py
```

`test_niveaux.py` utilise les corrections rÃ©ellement prÃ©sentes dans les dialogues source, crÃ©e des tÃ©moins positifs et un cas hors-scÃ©nario. `--tous` teste tous les scÃ©narios/niveaux d'une langue ; `--toutes-langues` prÃ©pare/exÃ©cute les trois corpus. Le test applique 7 secondes de pause entre les appels. Ne jamais prÃ©senter les cas `dry-run` comme des rÃ©sultats de performance.

## 8. Structure

- `agent.py` : conversation, prompts, Help, traduction et bilan ;
- `services/llm.py` : unique adaptateur Gemini / Claude ;
- `services/json_utils.py` : extraction et retry JSON ;
- `services/privacy.py` : masquage heuristique ;
- `sessions.py` : sessions, plafonds, erreurs et statistiques ;
- `scenarios_utils.py` : chargement/validation trilingue ;
- `importer_docx.py` : import des 3 documents Word ;
- `scenarios/fr|en|ar/` : 24 scÃ©narios JSON ;
- `outils/` : Ã©diteur JSON et dÃ©monstrateur vocal navigateur ;
- `../frontend/voice/` : pont STT/TTS Expo ;
- `docs/` : rÃ©fÃ©rentiels, rapport technique et vÃ©rifications.

