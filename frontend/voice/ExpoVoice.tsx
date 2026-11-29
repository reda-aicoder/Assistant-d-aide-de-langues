/**
 * Pont vocal natif Expo pour le Projet 9.
 * STT : expo-ai-kit, transcription locale sur l'appareil.
 * TTS : expo-speech, voix fournies par le système.
 *
 * Installation : npx expo install expo-ai-kit expo-speech
 * app.json : { "expo": { "plugins": [["expo-ai-kit", { "speech": true }]] } }
 * Après modification du plugin, créer un nouveau dev build natif (Expo Go ne suffit pas).
 */
import { useCallback, useEffect, useRef, useState } from "react";
import * as Speech from "expo-speech";
import {
  getSpeechRecognitionAvailability,
  getSupportedSpeechLocales,
  prepareSpeechRecognition,
  requestSpeechPermissionsAsync,
  streamTranscription,
} from "expo-ai-kit";

type VoiceLocale = "fr-FR" | "en-US" | "ar-SA";
type SpeechSession = ReturnType<typeof streamTranscription>;

export const LANGUAGE_LOCALES: Record<"fr" | "en" | "ar", VoiceLocale> = {
  fr: "fr-FR",
  en: "en-US",
  ar: "ar-SA", // arabe standard ; la prise en charge dépend du modèle installé sur l'appareil
};

function localeCorrespondante(demandee: VoiceLocale, disponibles: string[]): string | null {
  const exact = disponibles.find((locale) => locale.toLowerCase() === demandee.toLowerCase());
  if (exact) return exact;
  const base = demandee.split("-")[0].toLowerCase();
  return disponibles.find((locale) => locale.toLowerCase().startsWith(`${base}-`)) ?? null;
}

export function useSpeechToText(locale: VoiceLocale) {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [error, setError] = useState<string | null>(null);
  const sessionRef = useRef<SpeechSession | null>(null);

  const startListening = useCallback(async () => {
    if (sessionRef.current) {
      throw new Error("Une reconnaissance vocale est déjà en cours.");
    }
    setError(null);
    setTranscript("");

    try {
      const permission = await requestSpeechPermissionsAsync();
      if (!permission.granted) {
        throw new Error("Permission microphone / reconnaissance vocale refusée.");
      }

      const supportedLocales = await getSupportedSpeechLocales();
      const effectiveLocale = localeCorrespondante(locale, supportedLocales);
      if (!effectiveLocale) {
        throw new Error(`La reconnaissance ${locale} n'est pas proposée par cet appareil.`);
      }

      let availability = await getSpeechRecognitionAvailability({ locale: effectiveLocale });
      if (availability.status === "downloadable") {
        await prepareSpeechRecognition({ locale: effectiveLocale });
        availability = await getSpeechRecognitionAvailability({ locale: effectiveLocale });
      }
      if (availability.status !== "available") {
        const reason = "reason" in availability ? availability.reason : availability.status;
        throw new Error(`STT indisponible pour ${effectiveLocale} (${reason}).`);
      }

      const session = streamTranscription(
        (update) => setTranscript(update.text),
        { locale: effectiveLocale },
      );
      sessionRef.current = session;
      setIsListening(true);

      const result = await session.promise;
      setTranscript(result.text);
      setIsListening(false);
      sessionRef.current = null;
      return result.text;
    } catch (cause) {
      const message = cause instanceof Error ? cause.message : "Erreur de reconnaissance vocale.";
      setError(message);
      setIsListening(false);
      sessionRef.current = null;
      throw cause;
    }
  }, [locale]);

  const stopListening = useCallback(() => {
    sessionRef.current?.stop();
  }, []);

  useEffect(() => () => {
    sessionRef.current?.stop();
    void Speech.stop();
  }, []);

  return { isListening, transcript, error, startListening, stopListening, setTranscript };
}

/** Lit la réponse de l'agent et résout la Promise à la fin de la lecture. */
export async function speakAgentReply(text: string, locale: VoiceLocale): Promise<void> {
  if (!text.trim()) return;
  await Speech.stop();

  let selectedVoice: Awaited<ReturnType<typeof Speech.getAvailableVoicesAsync>>[number] | undefined;
  try {
    const voices = await Speech.getAvailableVoicesAsync();
    const language = locale.toLowerCase();
    const base = language.split("-")[0];
    selectedVoice = voices.find((voice) => voice.language?.toLowerCase() === language)
      ?? voices.find((voice) => voice.language?.toLowerCase().startsWith(`${base}-`));
  } catch {
    // On laisse le système choisir une voix à partir de la locale demandée.
  }

  return new Promise<void>((resolve, reject) => {
    Speech.speak(text, {
      language: selectedVoice?.language ?? locale,
      voice: selectedVoice?.identifier,
      rate: 0.9,
      pitch: 1.0,
      volume: 1.0,
      onDone: resolve,
      onStopped: resolve,
      onError: reject,
    });
  });
}

export async function stopAgentSpeech(): Promise<void> {
  await Speech.stop();
}
