# Dialogues de référence — V5 trilingue

Les trois documents Word sources sont conservés dans `docs/sources/`. Ils ont été importés sans remplacer leur contenu pédagogique par des dialogues générés.

- Français : `backend/ai/scenarios/fr/` — 8 scénarios, A1 à B2.
- English : `backend/ai/scenarios/en/` — 8 scénarios, A1 à B2.
- العربية الفصحى : `backend/ai/scenarios/ar/` — 8 scénarios, A1 à B2.

Chaque niveau contient un dialogue de 8 tours avec une réplique de l'agent et une de l'élève. Les répliques de l'agent sont utilisées comme exemples de style uniquement : l'agent doit improviser, rester dans le scénario et ne pas réciter le dialogue. Les répliques de l'élève servent à vérifier les corrections modèles et à construire les tests non-réseau.

Les corrections `corrections_modeles` et points positifs `points_positifs_modeles` conservent la phrase d'origine, la correction/remarque et le statut `preuve_dialogue`. Une anomalie d'appariement est signalée plutôt que réinterprétée automatiquement. Les fichiers `docs/archives/scenarios_v4/` sont des copies historiques de la version précédente ; les seuls scénarios actifs sont les sous-dossiers `fr`, `en`, `ar`.
