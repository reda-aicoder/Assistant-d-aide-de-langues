# Critères de correction — contrat multilingue v5

**Source de vérité :** les trois documents Word de Contenu pédagogique (français, anglais, arabe) et leurs tables `corrections_modeles` / `points_positifs_modeles`. L'agent analyse le message actuel de l'élève ; les exemples Word ne sont jamais injectés comme des erreurs qui n'ont pas été prononcées.

## Les 10 catégories canoniques du dashboard

| Catégorie JSON | Utilisation |
|---|---|
| `temps verbaux` | Temps et formes verbales, conjugaison |
| `accord` | Accord sujet-verbe et accords en nombre |
| `genre` | Genre masculin/féminin d'un nom ou déterminant |
| `article` | Article défini, indéfini ou partitif |
| `préposition` | Choix ou omission d'une préposition |
| `pronom` | Choix ou emploi d'un pronom |
| `subjonctif` | Mode subjonctif lorsqu'il est requis |
| `mot inexact` | Mot ou expression qui ne convient pas au sens voulu |
| `registre` | Formulation trop directe ou niveau de langue inadapté |
| `faux ami` | Mot ressemblant à un mot d'une autre langue mais de sens différent |

Les notes des documents EN/AR sont normalisées dans ces dix catégories. Exemples : `plural` / `subject-verb agreement` → `accord`, `verb tense` → `temps verbaux`, `polite form` → `registre`. Les libellés originaux sont conservés dans les champs de provenance.

## Contrat d'une erreur

```json
{
  "phrase": "I want a pizza.",
  "correction": "I would like a pizza.",
  "categorie": "registre",
  "explication": "Une demande polie est préférable dans cette situation."
}
```

`phrase` et `correction` doivent être des phrases complètes, dans la langue étudiée. `explication` est rédigée dans la langue d'aide configurée (`français simple` par défaut). Les catégories gardent les libellés canoniques communs aux trois langues.

## Règles de feedback

1. Ne jamais interrompre ni corriger pendant le dialogue.
2. Analyser uniquement le dernier message de l'élève à chaque tour.
3. Ne signaler que des erreurs certaines et présentes dans le texte réellement transmis.
4. Ignorer hésitations, répétitions orales, ponctuation, majuscules et prononciation (le STT peut déformer un mot).
5. En contexte de service, « je veux » peut devenir « je voudrais » et être classé `registre` si une formule polie est attendue.
6. Maximum conservé dans une session : 3 erreurs en A1/A2, 5 en B1/B2.
7. En fin de session : un point positif puis au maximum le nombre d'erreurs autorisé. Pas de note ou de score.

## Traçabilité des exemples source

Les corrections issues des Word portent `source_phrase`, `source_correction`, `remarque` et `preuve_dialogue`. Une ligne qui n'est pas retrouvée dans une phrase de l'élève est signalée comme anomalie de source, exclue des tests et ne doit pas être transformée en faute d'apprenant.
