# Interface de l'agent IA — contrat Anass ↔ Anfer

Fichier : `backend/app/agent/`. API publique exportée par `app.agent`.

```python
class ScenarioInfo:
    title: str
    language: Literal["fr", "en"]
    description: str
    agent_instruction: str
    opening_message: str
    vocabulary: list[str]

class Turn:
    role: Literal["agent", "student"]
    text: str

class ErrorItem:
    type: Literal["grammar", "vocabulary"]
    category: str
    original: str
    correction: str
    explanation: str

class AgentReply:
    text: str
    flagged: bool

class Recap:
    summary: str
    encouragement: str
    strengths: list[str]
    tips: list[str]
    errors: list[ErrorItem]
```

Fonctions publiques :

```python
generate_reply(scenario: ScenarioInfo, level: str, history: list[Turn], user_message: str) -> AgentReply

generate_recap(scenario: ScenarioInfo, level: str, history: list[Turn]) -> Recap

suggest_replies(scenario: ScenarioInfo, level: str, history: list[Turn]) -> list[str]  # exactement 3

translate_word(word: str, source_lang: str, target_lang: str, context: str | None = None) -> str

class AgentUnavailableError(Exception): ...  # à convertir en HTTP 503 côté API
```

## Mapping attendu côté routes

| Route API | Appel agent |
|---|---|
| `POST /sessions/{id}/messages` | `generate_reply(scenario, level, history, text)` |
| `POST /sessions/{id}/help` | `suggest_replies(scenario, level, history)` |
| `POST /sessions/{id}/translate` | `translate_word(word, source_lang, target_lang, context)` |
| `POST /sessions/{id}/end` | `generate_recap(scenario, level, history)` |

Règles d'intégration :

- `history` est l'historique préexistant ; pour `generate_reply`, le nouveau `user_message` est passé séparément et ne doit pas être dupliqué dans `history`.
- Utiliser `Turn(role="student", text=...)` pour l'élève et `Turn(role="agent", text=...)` pour les réponses précédentes de l'agent.
- Le scénario chargé depuis la base est converti en `ScenarioInfo` (langue `fr` ou `en`).
- Le niveau vient de la session (`A1` à `B2`).
- Les sorties `Recap.errors` sont persistées et présentées selon le schéma JSON du contrat.
- `suggest_replies` doit retourner exactement trois chaînes.
- Les exceptions `AgentUnavailableError` remontent sous forme 503 `AGENT_UNAVAILABLE`; ne pas fabriquer un recap en cas de panne IA.
- Ne pas enregistrer les clés ou le contenu personnel dans les logs.

## État fourni par Anass

- Référence Gemini : modèles communiqués/testés : dialogue/recap `gemini-3.5-flash-lite`, helper `gemini-3.1-flash-lite`. Cette livraison ajoute n8n Plan A et Gemini Plan B.
- `PROMPT_VERSION` annoncé : `1.1.0`.
- Résultat communiqué : `82 passed, 4 skipped` sur `tests/agent`.
- Tests live communiqués comme réussis lors d'une exécution ultérieure : `4 passed` ; un essai précédent a rencontré un HTTP 503 transitoire sur helper. Refaire les tests sur le commit intégré.
- Le PDF de synthèse affiche 95,2 %, mais indique « Pré-évaluation Claude (IA) - à valider par l'enseignant » et ne comporte pas de signature. Demander une preuve complémentaire avant de l'annoncer comme validation humaine signée.
