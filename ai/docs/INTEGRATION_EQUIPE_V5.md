# Fiche d'intégration équipe — Projet 9 / IA V5

Ce document indique les points de branchement sans inventer les routes HTTP qui restent à définir par Anfer.

## Pour Anfer — backend FastAPI / PostgreSQL

### Chargement d'un scénario

```python
from scenarios_utils import charger_scenario
from agent import nouvelle_conversation, tour, bilan
from sessions import nouvelle_session, ajouter_tour, terminer, vers_lignes

sc = charger_scenario("restaurant", langue="ar")  # fr | en | ar
historique = nouvelle_conversation(sc, niveau="A1")
session = nouvelle_session(eleve_id_anonyme, "restaurant", "A1", "ar")
```

### À chaque message élève

```python
resultat = tour(sc, "A1", historique, message_eleve)
ajouter_tour(session, message_eleve, resultat)
# À retourner au frontend : resultat = {"reponse": str, "erreurs": list}
```

`tour()` n'envoie au modèle que du texte anonymisé, jamais le fichier audio. Le frontend envoie la transcription texte. Chaque erreur comprend `phrase`, `correction`, `categorie`, `explication`.

### Fin de session

```python
bilan_final = bilan(sc, "A1", session["erreurs"], session["messages"])
terminer(session, bilan_final)
export_postgres = vers_lignes(session)
```

Le backend métier doit relier `export_postgres` à son schéma réel et appliquer aussi les plafonds côté serveur. La migration de colonne `langue` est décrite dans `format_donnees_session.md`. Les noms de routes, les schémas Pydantic FastAPI et la structure exacte des tables doivent être validés par Anfer avant intégration.

### Fonctions complémentaires

```python
from agent import suggestions_aide, traduire_mot

propositions = suggestions_aide(sc, "A1", historique)  # exactement 3 propositions
mot = traduire_mot("table", "en", "fr")                # un seul mot
```

## Pour Omar — React / Expo

1. Copier `frontend/voice/ExpoVoice.tsx` dans le frontend React Native.
2. Installer `expo-ai-kit` et `expo-speech`, puis activer le plugin STT dans `app.json`.
3. Réaliser un nouveau dev build/EAS build après modification du plugin.
4. À l'appui du micro, lancer `voice.startListening()` ; au relâchement, appeler `voice.stopListening()` puis attendre la Promise `startListening()` pour récupérer le texte final.
5. Afficher/laisser corriger la transcription puis appeler la route de conversation validée par Anfer.
6. Lire `resultat.reponse` avec `speakAgentReply(resultat.reponse, locale)` si la lecture vocale est activée.

Le hook vérifie la locale réellement disponible pour STT et recherche une voix système correspondante pour TTS. La langue arabe du corpus est l'arabe standard (ar-SA par défaut), pas la darija. Si le téléphone ne fournit pas de modèle ou de voix pour cette locale, afficher l'erreur et laisser la saisie texte disponible.

## Contrat JSON commun

```json
{
  "reponse": "...",
  "erreurs": [
    {
      "phrase": "I want a pizza.",
      "correction": "I would like a pizza.",
      "categorie": "registre",
      "explication": "Une demande polie convient mieux ici."
    }
  ]
}
```

Le retour final `bilan()` contient `point_positif` et `erreurs`, sans note ni score. Les explications sont en français simple par défaut.

## Pour Reda — QA

- Vérifier au minimum restaurant A1, B1 et B2 pour chacune des trois langues.
- Vérifier les cas sans erreur de `avis` B1 et `chemin` B1.
- Vérifier le cas hors-scénario / tentative de changement de rôle.
- Vérifier la langue, l'ouverture, le dialogue naturel, l'absence de correction pendant le dialogue et le bilan sans note.
- Tester STT/TTS sur un téléphone Android et iOS réel si disponibles ; vérifier séparément fr-FR, en-US et ar-SA.
- Ne pas convertir les cas `dry-run` en résultats QA : ils ne sont pas des appels modèle.
