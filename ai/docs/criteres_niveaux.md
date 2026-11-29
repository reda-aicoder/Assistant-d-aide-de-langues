# Critères CECRL A1 → B2 — corpus multilingue v5

## Priorité des sources

Les règles précises de `regles_niveaux[niveau]` dans chaque scénario proviennent du document Word de la langue étudiée. Elles priment sur les valeurs génériques de `config.json`. Elles ne doivent pas être remplacées par une longueur de phrase uniforme entre les langues.

| Niveau | Orientation générale | Comportement attendu | Maximum d'erreurs au bilan |
|---|---|---|---:|
| **A1** | Débutant | Échanges quotidiens très simples, vocabulaire concret, une question à la fois et reformulation | **3** |
| **A2** | Élémentaire | Échanges simples reliés, temps passés/futurs lorsque le scénario l'indique, choix clairs | **3** |
| **B1** | Intermédiaire | Phrases variées, connecteurs, questions ouvertes, raisons, suggestions et objections | **5** |
| **B2** | Intermédiaire avancé | Langue naturelle et nuancée, expressions, hypothèses, conditionnel et concessions selon le scénario | **5** |

## Longueur et progression selon la langue source

- **Français :** les valeurs exactes sont celles du document français et de chaque fiche scénario.
- **Anglais :** le document commun indique A1 de 5 à 8 mots et A2 de 8 à 12 mots par phrase ; B1 utilise des phrases variées et des connecteurs ; B2 privilégie la langue naturelle et nuancée.
- **Arabe standard :** le document commun indique A1 de 4 à 7 mots et A2 de 7 à 11 mots par phrase ; B1 utilise des connecteurs ; B2 utilise une langue naturelle et nuancée.

Les règles détaillées des scénarios peuvent préciser ces principes (par exemple les temps verbaux demandés, les questions, la politesse ou le degré de difficulté). Le moteur lit ces règles directement depuis le JSON de la langue choisie.

## Exemples de règles par corpus

- **Restaurant A1 :** vocabulaire concret et questions simples ; l'anglais demande une phrase de 5–8 mots, l'arabe standard de 4–7 mots.
- **Se présenter A2 :** questions sur la fin de semaine et emploi du passé/futur selon le document anglais ou arabe.
- **Donner son avis B1 :** opinion, justification et objection polie ; les dialogues modèles servent uniquement de repères.
- **Chemin B2 :** explications plus complexes, variantes, précautions et alternatives selon le document de langue.

## Bilan de session

Un point positif puis jusqu'à 3 erreurs en A1/A2 ou 5 en B1/B2. Aucune note, aucun score. Le bilan réutilise uniquement les erreurs réellement retenues pendant l'échange.
