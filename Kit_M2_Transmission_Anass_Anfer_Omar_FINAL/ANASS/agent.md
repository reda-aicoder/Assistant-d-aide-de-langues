# Agent IA — Projet 9 (Anass Souadi)

Module : `backend/app/agent/` · Tests : `backend/tests/agent/` · `PROMPT_VERSION` : voir `prompts.py`.

## 1. Architecture
| Fichier | Rôle |
|---|---|
| `schemas.py` | Interface figée (section 4.9) : `ScenarioInfo, Turn, ErrorItem, AgentReply, Recap` |
| `client.py` | **Seul** point d'appel à l'IA : timeout 20 s, 2 tentatives, tout échec → `AgentUnavailableError`, journal des tokens (sans contenu) |
| `prompts.py` | Tous les prompts + `PROMPT_VERSION` + nettoyage des textes non fiables |
| `levels.py` | Profils A1–B2 (`seed/level_profiles.json`, valeurs provisoires sinon), contrôle de longueur, taxonomie (`seed/error_taxonomy.json`) |
| `guardrails.py` | Vide / emoji / injection / langue inattendue / contenu inapproprié / données personnelles |
| `engine.py` | `generate_reply` (fenêtre de 12 tours, 1 relance si hors niveau, coupure propre) |
| `helpers.py` | `suggest_replies` (toujours 3), `translate_word` (traduction seule, 24 tokens max) |
| `recap.py` | `generate_recap` : sortie structurée (tool) → Pydantic → vérification de l'original |
| `playground.py`, `smoke.py`, `evals/`, `costs.py` | Terminal, test d'accès, évaluation, estimation de coût |

Modèles : `DIALOGUE_MODEL`, `RECAP_MODEL`, `HELPER_MODEL` (défauts `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`).
**À faire : vérifier ces noms sur docs.claude.com avant de les figer** (le plan l'exige).

## 2. Comportement
- **Dialogue** : rôle uniquement, langue du scénario, 1 question max, aucune correction, hors-sujet redirigé, données fictives, adapté aux mineurs. Historique : 12 derniers tours. Message élève tronqué à 500 caractères.
- **Prévention sans appel IA** (économie) : message vide → « tu peux répéter ? » ; insulte/contenu grossier (liste courte `guardrails.py`) → refus bienveillant + `flagged=true`.
- **Marqueur `[[FLAG]]`** : le modèle l'ajoute au début de sa réponse si le message est inapproprié ou si l'élève semble en détresse ; le moteur le retire et met `flagged=true`.
- **Niveau** : contrôle automatique (mots/phrase, phrases) → 1 relance → `truncate_clean` (garde la question finale).
- **Texte d'enseignant** (`agent_instruction`) : non fiable → délimiteurs `<<<TEACHER_INSTRUCTION … >>>`, 1 500 caractères max, délimiteurs retirés, placé APRÈS les règles et suivi d'un rappel que les règles priment.
- **Récap** : analyse des tours élève seulement ; `original` doit apparaître dans un message élève (comparaison insensible à la casse / ponctuation de bord / apostrophes) sinon l'erreur est supprimée ; doublons supprimés ; max 8 ; catégorie hors taxonomie → `G_OTHER`/`V_OTHER` ; le type est aligné sur le préfixe du code. Mots interdits (« mauvais, nul, échec, faux » + équivalents anglais) : interdits dans le prompt **et** remplacés en filet de sécurité. Explications en français pour A1–A2, langue étudiée pour B1–B2.
- **Pannes** : clé absente/invalide, réseau, quota, timeout → `AgentUnavailableError` (l'API répond 503). Si le **format** du récap est invalide 2 fois → récap minimal valide (sans erreur). Une panne IA pendant le récap remonte en 503 (le récap n'est pas inventé).

## 3. Utilisation
```bash
cd backend
export ANTHROPIC_API_KEY=...            # dans .env, jamais dans Git
python -m app.agent.smoke
python -m app.agent.playground --scenario restaurant-fr --level A2   # /aide /traduire mot /fin /quit
pytest backend/tests/agent              # sans réseau
pytest -m live backend/tests/agent/test_live.py   # appels réels, à la main
python -m app.agent.evals --mode all --out eval.json
```
Logs : logger `app.agent.usage` → `fn, role, model, input_tokens, output_tokens, latency_ms, prompt_version`.

## 4. Ajouter une langue ou un scénario
- **Scénario** : uniquement du contenu (`backend/seed/scenarios.json`, Karim Nouimi) : aucun code à changer.
- **Langue** : (1) `Language` dans `schemas.py` ⚠ contrat figé → accord de Reda requis ; (2) `LANG_NAMES` (`prompts.py`) ; (3) textes `_CANNED` (`guardrails.py`), `_BANK` / `_MINIMAL_SUMMARY` (`recap.py`), `_FALLBACK` (`helpers.py`) ; (4) mots de `_FR_WORDS/_EN_WORDS` ; (5) incrémenter `PROMPT_VERSION`.

## 5. Coûts (à mesurer — aucun chiffre inventé ici)
Les tarifs ne sont pas codés en dur. Procédure :
1. Faire une session réelle de 10 échanges (playground ou M1), puis `costs.avg_from_usage()` donne les moyennes de tokens.
2. `PRICE_DIALOGUE_IN=… PRICE_DIALOGUE_OUT=… PRICE_HELPER_IN=… PRICE_HELPER_OUT=… PRICE_RECAP_IN=… PRICE_RECAP_OUT=… python -m app.agent.costs` (USD / million de tokens, depuis la page de tarifs Anthropic).
3. Coût / élève / jour = coût d'une session × 5 (limite : 20 messages max par session).
Leviers déjà en place : `max_tokens` bas par niveau, fenêtre de 12 tours, pas d'appel IA pour message vide/inapproprié, modèle économique pour dialogue/aide/traduction.

| Mesure | Valeur | Date |
|---|---|---|
| Médiane délai dialogue (objectif < 4 s) | _à remplir (Jour 5)_ | |
| Tokens moyens / échange (in / out) | _à remplir_ | |
| Coût d'une session de 10 échanges | _à remplir_ | |

## 6. Évaluation (à lancer avec les vraies transcriptions de Karim Nouimi)
Objectifs : ≥ 70 % d'erreurs attendues retrouvées, < 10 % inventées, ≥ 85 % jugées correctes par l'enseignant, aucun mot interdit.
`evals/transcripts/*.json` : liste d'objets `{id, scenario (slug ou objet), level, history:[{role: agent|student, text}], expected_errors:[{original, category?}]}` (un exemple est fourni ; adapter `evals/__main__.py` si Karim livre un autre format).

| Date | PROMPT_VERSION | Rappel | Inventées | Remarques |
|---|---|---|---|---|
| _à remplir_ | | | | |

## 7. Limites connues
- Listes de mots inappropriés / injection / langues : courtes et heuristiques, à enrichir avec les retours du pilote ; aucune détection fiable de l'arabe vulgaire.
- La détection de « correction pendant la conversation » et de sortie de rôle n'est pas automatisable : relecture manuelle des 10 profils (`evals --mode dialogue`).
- La vérification de l'original est littérale : une vraie erreur paraphrasée par le modèle est supprimée (on préfère manquer une erreur qu'en inventer une).
- Texte issu de la reconnaissance vocale : ponctuation/majuscules/accents ignorés dans le récap.
- Formats de `level_profiles.json` / `error_taxonomy.json` / `scenarios.json` supposés (chargeur tolérant) : à confirmer avec Karim Nouimi.
- Dépendances à signaler dans le rapport du jour : `anthropic`, `pydantic>=2` (fichier `requirements.txt` géré par Karim Anfer).
