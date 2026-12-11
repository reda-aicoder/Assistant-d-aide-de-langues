# Architecture STT / TTS — version 5

**Objectif :** pratiquer oralement en français, anglais et arabe standard, sans ajouter de clé vocale payante au MVP.

## Choix pour l'application React / Expo

| Fonction | Web / test local | Mobile Expo | Remarque |
|---|---|---|---|
| STT (voix → texte) | Web Speech API (`SpeechRecognition`) | `expo-ai-kit` (`streamTranscription`) | STT natif Expo sur l'appareil ; disponibilité selon système et locale |
| TTS (texte → voix) | Web Speech API (`speechSynthesis`) | `expo-speech` (`Speech.speak`) | Utilise les voix fournies par le navigateur ou le système |

### Codes de langue

| Langue | Locale STT/TTS par défaut | Corpus |
|---|---|---|
| Français | `fr-FR` | Français |
| English | `en-US` | English |
| العربية الفصحى | `ar-SA` | Arabe standard (le Word n'est pas en darija) |

Les locales sont des préférences, pas une garantie de disponibilité : le frontend doit vérifier les capacités du téléphone et afficher un message ou revenir à la saisie texte si la langue n'est pas prise en charge.

## Installation Expo

```bash
npx expo install expo-ai-kit expo-speech
```

Activer STT dans `app.json` sans supprimer les autres plugins :

```json
{
  "expo": {
    "plugins": [["expo-ai-kit", { "speech": true }]]
  }
}
```

Le plugin natif doit être suivi d'un nouveau build/development client ; Expo Go ne suffit pas pour ce STT. Selon la documentation actuelle d'Expo AI Kit, la reconnaissance sur appareil nécessite iOS 26+ ou Android 12+. Les modèles de langue peuvent être téléchargés par le système à la première utilisation. `expo-speech` prend en charge Android, iOS et Web ; les voix présentes dépendent du système.

## Flux de conversation

1. L'élève choisit la langue et appuie sur le microphone.
2. Le STT local transcrit le message dans `fr-FR`, `en-US` ou `ar-SA`.
3. Le frontend transmet le texte transcrit à la fonction de conversation FastAPI exposée par Anfer.
4. Le backend IA renvoie `reponse` et `erreurs` en JSON ; aucune donnée audio n'est envoyée au fournisseur LLM par le pont vocal natif.
5. Le frontend affiche la réponse, puis appelle TTS avec la locale choisie si la lecture vocale est activée.
6. La transcription peut être corrigée par l'élève avant l'envoi ; le mode texte reste disponible.

Le fichier `frontend/voice/ExpoVoice.tsx` fournit le hook STT, vérifie les locales supportées par l’appareil via `getSupportedSpeechLocales`, tente de préparer le modèle de reconnaissance lorsqu’il est téléchargeable et choisit une voix TTS installée correspondant à la langue. `backend/ai/outils/test_voix.html` est une page de test autonome pour les navigateurs Chromium compatibles ; elle ne remplace pas l'intégration React/Expo.

## Vie privée et limites

- Demander le microphone seulement après un clic explicite.
- Ne pas envoyer l'audio au LLM ; seul le texte transcrit part vers l'agent.
- Ne pas demander de nom, adresse précise, téléphone ou e-mail. Les filtres backend masquent des données personnelles évidentes, mais ne détectent pas tous les cas : le frontend et le backend métier doivent aussi éviter les données inutiles.
- STT natif : support dépendant de l'OS, du modèle disponible et de la locale réellement proposée par le téléphone. Vérifier `getSpeechRecognitionAvailability({ locale })` avant de démarrer.
- TTS : la voix et sa qualité dépendent du système. Sur iOS, le mode silencieux peut empêcher la lecture selon les réglages.
- Sur navigateur, `SpeechRecognition` n'est pas supporté uniformément et peut dépendre d'un service distant du navigateur. Tester sur Chrome/Edge en `localhost` ou HTTPS.

## Test manuel de l'équipe

Enregistrer 10 phrases par langue, avec plusieurs accents d'apprenants, puis calculer le taux de mots correctement transcrits. Écouter les réponses TTS et noter intelligibilité et naturel. Aucun score de qualité n'est présumé dans ce dépôt.
