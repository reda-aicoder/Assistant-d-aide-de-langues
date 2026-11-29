# STT / TTS — intégration Expo du Projet 9

Ce dossier contient le pont vocal destiné à Omar (React Native / Expo).

- **STT** : `expo-ai-kit`, reconnaissance vocale sur l'appareil, en direct, sans envoyer l'audio à Gemini. Le hook consulte les locales STT réellement disponibles avant de démarrer.
- **TTS** : `expo-speech`, synthèse vocale native Android/iOS/Web. Le pont sélectionne une voix installée correspondant à la locale quand elle existe.
- **Langues** : `fr-FR`, `en-US`, `ar-SA` (arabe standard du document pédagogique).

## Installation côté application Expo

```bash
npx expo install expo-ai-kit expo-speech
```

Activer la reconnaissance vocale dans `app.json` (fusionner avec les plugins existants, ne pas remplacer la config de l'app) :

```json
{
  "expo": {
    "plugins": [
      ["expo-ai-kit", { "speech": true }]
    ]
  }
}
```

Après l'ajout du plugin, un nouveau build natif/dev client est nécessaire : la fonction STT ne fonctionne pas dans Expo Go. Le STT local nécessite iOS 26+ ou Android 12+ selon la documentation du paquet. Les langues disponibles varient selon l'appareil : l'application doit gérer le statut `unavailable`.

## Exemple d'utilisation dans l'écran de conversation

```tsx
import { LANGUAGE_LOCALES, speakAgentReply, useSpeechToText } from "./voice/ExpoVoice";

const locale = LANGUAGE_LOCALES[language]; // fr | en | ar
const voice = useSpeechToText(locale);

async function envoyerAuBackendEtLire() {
  const texteEleve = voice.transcript;
  if (!texteEleve.trim()) return;
  // Utiliser ici la fonction API réellement définie avec Anfer.
  const resultat = await conversationApi.envoyerMessage(sessionId, texteEleve);
  // Le backend renvoie { reponse, erreurs }.
  await speakAgentReply(resultat.reponse, locale);
}
```

Le nom `conversationApi.envoyerMessage` est un exemple de fonction frontend, pas une route HTTP imposée. Il doit être remplacé par la fonction que l'équipe Backend expose.

Pour la capture : appeler `const attente = voice.startListening()` lors de l'appui sur le micro, puis `voice.stopListening()` lors du relâchement ; attendre ensuite `const texte = await attente`. Le hook expose également `transcript`, `isListening` et `error`. Après la réponse du backend, appeler `await speakAgentReply(resultat.reponse, locale)`. Le bouton de lecture doit rester facultatif.

## Limites à vérifier

- Les voix TTS et les modèles STT installés dépendent du téléphone et du système.
- La reconnaissance arabe est configurée en `ar-SA` pour l'arabe standard ; le hook vérifie les locales installées et accepte une variante `ar-*` disponible. Le contenu source est en arabe standard, pas en darija.
- Pour iOS en mode silencieux, le son TTS peut être muet selon la configuration système.
- Le microphone doit être demandé uniquement après une action claire de l'élève.
