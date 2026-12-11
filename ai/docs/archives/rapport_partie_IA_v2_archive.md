# Partie IA — Assistant d'aide en langues (mise à jour v2)

> Bloc technique prêt à intégrer au rapport de projet. Le rapport original n'était pas inclus dans l'archive reçue ; ce fichier ne prétend donc pas modifier ce document source.

## 1. Corpus de scénarios pédagogiques

La partie IA s'appuie sur le document Word validé par le responsable Contenu pédagogique. Le corpus français comprend huit scénarios (19 corrections modèles et 46 points positifs modèles) : au restaurant, se présenter, à l'hôpital, entretien d'embauche, gare/aéroport, demander son chemin, faire des achats et donner son avis. Chaque scénario est décliné en quatre niveaux CECRL (A1, A2, B1, B2) et contient une fiche, les étapes de l'échange, un prompt commun, des règles spécifiques à chaque niveau, une ouverture adaptée, un dialogue modèle de huit tours, des corrections et des points positifs.

Les dialogues modèles servent uniquement de références de style : l'agent doit improviser et ne pas réciter les exemples. Trois fichiers anglais (`en_airport`, `en_job_interview`, `en_shopping`) sont présents comme brouillons, mais ne constituent pas encore un corpus anglais complet validé.

## 2. Adaptation au niveau CECRL

Le prompt tient compte du niveau choisi par l'élève. Les règles détaillées de `regles_niveaux[niveau]`, importées du document Word, sont prioritaires sur les paramètres génériques de `config.json`. Le système adapte notamment la longueur des phrases, le vocabulaire, les temps verbaux, les connecteurs et le type de relance. L'ouverture du dialogue est également choisie selon le niveau.

Les limites de bilan sont de trois erreurs au maximum en A1/A2 et de cinq en B1/B2. Le système conserve également une limite de douze tours dans l'interface terminal et de cinq sessions par élève et par jour.

## 3. Critères de détection et de correction

L'agent ne corrige jamais l'élève pendant la conversation. Il poursuit le scénario, conserve les erreurs certaines et les explique à la fin. Chaque erreur respecte le format suivant :

- `phrase` : phrase complète prononcée par l'élève ;
- `correction` : phrase complète corrigée ;
- `categorie` : une des dix catégories officielles ;
- `explication` : explication courte et bienveillante.

Les dix catégories sont : temps verbaux, accord, genre, article, préposition, pronom, subjonctif, mot inexact, registre et faux ami. L'agent ignore notamment les hésitations, les répétitions naturelles, la ponctuation sans incidence et les erreurs de transcription vocale manifestes. Une formulation directe comme « je veux » peut être reformulée en « je voudrais » dans une situation de service où la politesse est attendue.

Le bilan final présente un seul point positif, puis les erreurs retenues dans la limite du niveau. Aucune note ni aucun score n'est attribué.

## 4. Données de conversation et exploitation backend

Chaque session conserve un identifiant anonyme, le scénario, le niveau, les dates de début et de fin, la transcription des messages, les erreurs et le bilan final. Le format d'une erreur est commun au module IA et au backend FastAPI : `phrase`, `correction`, `categorie`, `explication`.

Le module `sessions.py` calcule le nombre de tours, le nombre d'erreurs, les statistiques par catégorie et les corrections les plus fréquentes. La fonction `vers_lignes()` prépare les enregistrements pour les tables PostgreSQL `sessions` et `erreurs`. La transcription et le bilan peuvent être conservés en JSONB.

## 5. Modèle et configuration

Le fournisseur configuré est Gemini Flash. Le modèle est défini par la variable `GEMINI_MODEL` (valeur par défaut `gemini-2.5-flash`) et la clé est lue depuis `GEMINI_API_KEY` via les variables d'environnement ou le fichier `.env` local. La clé ne doit jamais être intégrée au code ou commitée. La disponibilité du modèle et les limites gratuites doivent être vérifiées dans Google AI Studio.

## 6. État des vérifications

Les validations locales effectuées sur cette version couvrent la compilation Python, la validation des onze fichiers JSON, l'import du document Word (8 scénarios, 19 corrections et 46 points positifs), le format des erreurs, les statistiques, les plafonds par niveau et la préparation de 24 cas de test (19 corrections connues, 4 témoins positifs et 1 cas hors-scénario). Les appels réseau Gemini, le test vocal STT/TTS et le test final avec une clé API renouvelée restent à effectuer par l'équipe. Aucun résultat réseau n'est présenté comme acquis dans cette version.

Le document Word source fait ressortir deux points positifs dont la phrase de référence ne correspond pas à une phrase de l'élève dans le dialogue (`se_presenter` B1 et `gare_aeroport` B2). Ils sont conservés sans modification afin de respecter la source pédagogique ; ils sont signalés pour vérification par le responsable Contenu pédagogique.
