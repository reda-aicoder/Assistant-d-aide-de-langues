# Corpus de scénarios v5 — français, anglais, arabe

## Structure importée

Le Projet 9 dispose maintenant de trois corpus provenant des trois documents Word fournis. Chaque corpus contient les mêmes huit identifiants de scénarios, chacun décliné sur les quatre niveaux CECRL A1, A2, B1 et B2. Chaque combinaison scénario/niveau contient un dialogue modèle de huit tours.

| Identifiant commun | Français | English | العربية |
|---|---|---|---|
| `restaurant` | Au restaurant | At the restaurant | في المطعم |
| `se_presenter` | Se présenter | Introducing yourself | تقديم النفس |
| `hopital` | À l'hôpital | At the hospital | في المستشفى |
| `entretien` | Entretien d'embauche | Job interview | مقابلة عمل |
| `gare_aeroport` | Gare / aéroport | Train station / airport | المحطة أو المطار |
| `chemin` | Demander son chemin | Asking for directions | السؤال عن الطريق |
| `achats` | Faire des achats | Shopping | التسوق |
| `avis` | Donner son avis | Giving your opinion | إبداء الرأي |

## Statistiques d'import

| Corpus | Scénarios | Niveaux par scénario | Tours modèle | Corrections du Word | Points positifs du Word |
|---|---:|---:|---:|---:|---:|
| Français | 8 | 4 | 256 | 19 | 46 |
| English | 8 | 4 | 256 | 32 | 38 |
| العربية | 8 | 4 | 256 | 14 | 52 |
| **Total** | **24** | **96 combinaisons** | **768** | **65** | **136** |

Les chiffres représentent les lignes importées des tableaux Word, pas une mesure de performance du modèle.

## Champs de chaque JSON

- `id`, `titre`, `langue`, `code_langue`, `locale` : métadonnées et code de langue.
- `objectif`, `role_agent`, `etapes`, `prompt_scenario` : fiche et prompt pédagogique source.
- `regles_niveaux` : consignes A1, A2, B1 et B2 issues du document correspondant.
- `ouverture` : première réplique de l'agent pour chaque niveau.
- `dialogues_modeles` : huit répliques agent/élève par niveau, à utiliser comme exemples de style et jamais à réciter.
- `corrections_modeles` : phrase complète, correction complète, catégorie normalisée et métadonnées de la ligne source.
- `points_positifs_modeles` : exemples positifs et notes du document source.
- `source_document` : nom du document Word importé.

## Normalisation et traçabilité

Les catégories du dashboard sont communes aux trois langues : temps verbaux, accord, genre, article, préposition, pronom, subjonctif, mot inexact, registre et faux ami. Les libellés anglais et arabes des tableaux sont convertis vers ces catégories sans modifier la formulation source conservée dans `remarque`, `source_phrase` et `source_correction`.

Lorsqu'un fragment du tableau de correction est retrouvé dans une phrase prononcée par l'élève, le JSON enregistre la phrase complète et sa version complète corrigée. La propriété `preuve_dialogue` indique si l'association avec le dialogue modèle a été vérifiée. Les anomalies (`preuve_dialogue: false`) sont conservées pour audit et exclues des tests automatiques ; elles ne sont pas transformées en erreurs de l'élève.

## Sources de vérité

Les documents Word de Contenu pédagogique se trouvent dans `docs/sources/`. Pour régénérer un corpus, voir les commandes dans `backend/ai/scenarios/LISEZ-MOI.md`. Ne pas modifier les JSON à la main si un changement pédagogique doit être répercuté : modifier le Word source, puis relancer l'import correspondant.
