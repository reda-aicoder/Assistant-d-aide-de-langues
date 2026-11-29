# Format des données de conversation — v5 trilingue

**Pour :** Anfer (backend FastAPI / PostgreSQL) · **Module :** `backend/ai/sessions.py`

## Exemple de session

```json
{
  "session_id": "uuid",
  "eleve_id": 12,
  "scenario_id": "restaurant",
  "langue": "en",
  "niveau": "A1",
  "debut": "2026-11-29T10:00:00",
  "fin": "2026-11-29T10:08:00",
  "messages": [
    {"role": "eleve", "texte": "I want a pizza."},
    {"role": "agent", "texte": "Certainly. Would you like a drink?"}
  ],
  "erreurs": [
    {
      "phrase": "I want a pizza.",
      "correction": "I would like a pizza.",
      "categorie": "registre",
      "explication": "Une demande polie est préférable dans ce contexte."
    }
  ],
  "bilan": {
    "point_positif": "Tu as participé à l'échange.",
    "erreurs": []
  }
}
```

`langue` prend les valeurs `fr`, `en`, `ar`. Le scénario et le niveau sont sélectionnés dans le corpus correspondant : `scenarios/<langue>/<scenario_id>.json`. `eleve_id` reste un identifiant anonyme ; le nom, l'e-mail ou le téléphone de l'élève ne doivent pas être transmis au LLM.

## Évolution du schéma PostgreSQL

```sql
ALTER TABLE sessions
ADD COLUMN IF NOT EXISTS langue TEXT NOT NULL DEFAULT 'fr'
CHECK (langue IN ('fr', 'en', 'ar'));
```

Pour une nouvelle base, ajouter directement `langue TEXT NOT NULL DEFAULT 'fr' CHECK (langue IN ('fr','en','ar'))` à la table `sessions`. Les tables `sessions` et `erreurs` restent sinon compatibles avec le schéma v4.

## Statistiques et export

`sessions.stats(session)` renvoie `nb_tours`, `nb_erreurs`, `par_categorie`, `top_corrections` et `langue`. `sessions.stats_classe(sessions)` renvoie les mêmes compteurs à l'échelle du groupe ainsi que `sessions_par_langue`.

`sessions.vers_lignes(session)` renvoie :
- `session` : champs de la table Sessions, dont `langue`, transcription et bilan JSONB ;
- `erreurs` : lignes contenant `session_id`, `phrase`, `correction`, `categorie`, `explication`.

## Limites

- 5 sessions maximum par élève et par jour (`peut_demarrer`).
- 12 tours maximum par session dans le module agent.
- 3 erreurs conservées en A1/A2, 5 en B1/B2.
- Aucun identifiant personnel n'est envoyé dans le prompt. Un masquage préventif de certains e-mails, numéros, noms déclarés et adresses est appliqué avant l'appel LLM ; le frontend doit aussi éviter d'envoyer des données personnelles.

## Fonctions consommées par FastAPI

| Fonction | Rôle |
|---|---|
| `charger_scenario(id, langue)` | charge un scénario dans `fr`, `en` ou `ar` |
| `nouvelle_conversation(sc, niveau)` | prépare l'ouverture adaptée au niveau |
| `tour(sc, niveau, historique, message)` | conversation, analyse du dernier message et filtre des erreurs |
| `suggestions_aide(sc, niveau, historique)` | renvoie exactement trois réponses possibles |
| `traduire_mot(mot, langue_source, langue_cible)` | traduit un seul mot |
| `bilan(sc, niveau, erreurs, messages)` | un point positif + erreurs retenues, sans note |
| `nouvelle_session(...)`, `ajouter_tour(...)` | enregistre et applique les limites |
| `vers_lignes(session)` | prépare les données PostgreSQL |

Le schéma de requête HTTP reste à convenir avec Anfer ; le module ne présume pas le chemin de ses endpoints FastAPI.
