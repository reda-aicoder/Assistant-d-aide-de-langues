# Partie IA — Assistant d'aide en langues (version 5)

> Texte technique à intégrer dans le rapport final du Projet 9. Le rapport scolaire original complet n'était pas joint à l'archive ; ce fichier constitue la section IA mise à jour, pas une modification du rapport absent.

## 1. Objectif et périmètre

La partie IA du Projet 9 fournit un partenaire de conversation pour l'entraînement oral. L'agent joue un rôle dans un scénario, dialogue avec l'élève dans la langue étudiée, adapte ses répliques au niveau CECRL A1 à B2 et garde les erreurs pour la fin de la session. Il n'interrompt pas la conversation pour corriger l'élève. Le module expose aussi une aide proposant trois réponses possibles et une fonction de traduction d'un mot.

Le backend métier, l'authentification, la base PostgreSQL et les interfaces web/mobile restent intégrés par les autres membres de l'équipe. Le module IA expose des fonctions Python appelables depuis FastAPI.

## 2. Corpus pédagogique trilingue

Trois documents Word de référence sont maintenant intégrés : français, anglais et arabe standard. Chacun comprend huit scénarios et quatre niveaux (A1, A2, B1, B2), avec fiche, étapes, prompt système, règles de niveau, ouverture, dialogue modèle de huit tours, corrections et points positifs.

Les huit identifiants communs sont `restaurant`, `se_presenter`, `hopital`, `entretien`, `gare_aeroport`, `chemin`, `achats` et `avis`. Le corpus forme donc 24 scénarios de langue, 96 combinaisons scénario/niveau et 768 répliques de dialogue modèle.

Les documents Word restent la source de vérité et sont archivés dans `docs/sources/`. Les scripts importent les tableaux en JSON dans `backend/ai/scenarios/fr`, `en` et `ar`. Les catégories de correction des trois documents sont normalisées vers les dix catégories communes du dashboard : temps verbaux, accord, genre, article, préposition, pronom, subjonctif, mot inexact, registre et faux ami.

Les lignes de corrections des Word sont développées en phrases complètes lorsque leur extrait fautif peut être retrouvé dans une phrase de l'élève. Une propriété `preuve_dialogue` permet d'identifier les anomalies de correspondance. Les éléments non vérifiés sont conservés pour audit, mais exclus des tests et des erreurs automatiques.

## 3. Adaptation aux niveaux

Pour une session, le backend choisit la langue, l'identifiant du scénario et le niveau CECRL. Le moteur charge le JSON correspondant, choisit l'ouverture du niveau, applique d'abord les règles pédagogiques du document source et utilise `config.json` seulement comme secours. Jusqu'à trois répliques de l'agent issues du dialogue modèle servent d'exemples de style, jamais de texte à réciter.

Les longueurs de phrases sont celles des sources : le Word anglais indique A1 de 5 à 8 mots et A2 de 8 à 12 ; le Word arabe standard indique A1 de 4 à 7 mots et A2 de 7 à 11. Le français suit ses propres règles de niveau et les précisions de chaque scénario. B1 privilégie les connecteurs et les questions ouvertes ; B2 une langue naturelle et nuancée.

## 4. Conversation et analyse des erreurs

Pendant le dialogue, l'agent répond dans la langue cible, reste dans le scénario, pose une seule question à la fois et ne montre pas les corrections. À chaque tour, l'analyse porte uniquement sur le dernier message de l'élève. Une erreur retenue contient :

- `phrase` : phrase complète de l'élève ;
- `correction` : phrase complète corrigée ;
- `categorie` : l'une des dix catégories communes ;
- `explication` : explication courte, en français simple par défaut.

Le backend rejette une erreur si la phrase annoncée ne correspond pas exactement à une phrase complète du message reçu, si la correction est vide ou si la catégorie n'est pas dans la liste officielle. Le bilan de fin de session contient un point positif, puis au maximum trois erreurs pour A1/A2 ou cinq pour B1/B2. Il n'ajoute aucune note ni aucun score.

## 5. Architecture fournisseur interchangeable

Les appels aux modèles sont isolés dans `services/llm.py`. Le contrat unique est `ask_llm(system_prompt, messages, json_mode=False) -> str`; l'historique utilise les rôles neutres `user` et `assistant`. `LLM_PROVIDER=gemini` active le SDK officiel `google-genai`; le squelette `LLM_PROVIDER=claude` utilise le SDK Anthropic et le paramètre `system` séparé. Les clés et les noms de modèles proviennent du fichier `.env` local ou de l'environnement. Les autres modules n'importent aucun SDK fournisseur.

Gemini est le fournisseur par défaut du projet. Le modèle est configurable par `GEMINI_MODEL` et la valeur par défaut de cette V5 est `gemini-3.5-flash-lite`. Mise à jour importante au 29 novembre 2026 : Google a annoncé le 2 novembre la dépréciation de `gemini-2.5-flash`, son retrait de la sélection AI Studio et le routage des requêtes vers Gemini 3.5 Flash-Lite à compter du 1er décembre 2026. La fiche officielle de Gemini 3.5 Flash-Lite indique un palier sans frais. Les limites effectives dépendent toutefois du compte et du projet AI Studio ; le quota gratuit ne doit pas être considéré comme illimité. L’adaptateur n’envoie pas `temperature`, `top_p` ou `top_k` à Gemini. Le changement vers Claude nécessite de configurer `ANTHROPIC_API_KEY` et un `CLAUDE_MODEL` disponible sur le compte ; aucun identifiant de modèle Claude n’est présumé.

`services/json_utils.py` retire les fences Markdown, extrait le JSON, effectue le parsing avec gestion d'erreurs et réessaie une fois en cas de JSON invalide. Le modèle de données est ensuite validé avec Pydantic.

## 6. Fonctions d'aide et de traduction

`suggestions_aide(sc, niveau, historique)` renvoie exactement trois propositions courtes dans la langue cible. `traduire_mot(mot, langue_source, langue_cible)` traduit un seul mot et renvoie aussi un exemple d'utilisation. Ces fonctions utilisent la même passerelle LLM et le même helper JSON que la conversation.

## 7. Reconnaissance et synthèse vocales

Le module vocal distingue STT (parole vers texte) et TTS (texte vers parole). Pour l'application Expo, `frontend/voice/ExpoVoice.tsx` utilise `expo-ai-kit` pour la transcription locale sur l'appareil et `expo-speech` pour lire les réponses de l'agent. Les locales par défaut sont `fr-FR`, `en-US` et `ar-SA` (arabe standard). La prise en charge dépend du téléphone, de sa version système et des modèles de langue disponibles. La reconnaissance native nécessite un build Expo natif et n'est pas disponible dans Expo Go selon les prérequis actuels d'Expo AI Kit.

`backend/ai/outils/test_voix.html` propose également un test autonome de STT/TTS dans un navigateur compatible. Le flux cible est : microphone → transcription texte → fonction de conversation backend → réponse JSON → lecture TTS. L'audio n'est pas envoyé au LLM par l'intégration vocale native.

## 8. Données, sécurité et limites

Les sessions comportent un identifiant anonyme, le scénario, la langue, le niveau, les messages, les erreurs et le bilan. `sessions.py` calcule les statistiques par catégorie et par langue, puis prépare les lignes pour PostgreSQL. Le système limite les sessions à cinq par élève et par jour, les tours à douze par session et les erreurs selon le niveau.

Un masque préventif remplace les e-mails, numéros, noms déclarés et adresses évidentes avant l'appel LLM. Ce masque est heuristique et ne peut pas garantir l'identification de toute donnée personnelle : les interfaces doivent éviter de demander ou d'envoyer des données personnelles réelles. Les demandes de changement de rôle ou de consignes reçues dans le dialogue sont ignorées.

## 9. Vérifications et statut

Les tests locaux exécutés pendant la préparation de la V5 sont : compilation Python réussie ; validation structurelle de 24/24 JSON ; 15 tests unitaires réussis ; préparation de 181 cas en `--dry-run --toutes-langues` avec zéro appel réseau. La validation signale 23 anomalies de correspondance dans les tableaux source (points positifs génériques, lignes non attribuables à l'élève ou extraits non retrouvés). Elles sont conservées et signalées, mais les cas qui ne possèdent pas de preuve dans le dialogue sont exclus des tests. Les tests en ligne avec Gemini/Claude appliquent sept secondes de pause entre appels et n'écrivent que les réponses réellement obtenues.

Les appels réels aux fournisseurs, les tests STT/TTS sur appareils et l'intégration à l'API FastAPI d'Anfer restent à effectuer par l'équipe. Aucun résultat de qualité, de quota ou de performance réseau n'est déclaré avant ces essais. Les documents sources comportent quelques lignes positives/corrections qui ne correspondent pas à une phrase de l'élève ; elles sont signalées dans `scenarios.json` via `preuve_dialogue` et dans la documentation de validation, sans être modifiées silencieusement.

## 10. Références techniques consultées

- Google Gemini API — [notes de version](https://ai.google.dev/gemini-api/docs/changelog) (dépréciation Gemini 2.5 Flash annoncée le 2 novembre 2026 ; migration vers Gemini 3.5 Flash-Lite avant le 1er décembre 2026).
- Google Gemini API — [fiche modèle Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) (modèle stable et palier gratuit affiché dans la tarification officielle).
- Expo AI Kit — [guide Speech-to-Text](https://expo-ai-kit.dev/guides/speech) (transcription sur l'appareil, disponibilité par OS et locale).
- Expo — [documentation expo-speech](https://docs.expo.dev/versions/latest/sdk/speech/) (synthèse vocale native Android/iOS/Web).
