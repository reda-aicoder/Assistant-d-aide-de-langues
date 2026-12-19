import { useEffect, useRef, useState } from 'react'
import { LEVELS } from '@shared/constants.js'
import { api } from './api.js'
import { useI18n } from "@shared/i18n/I18nContext.jsx";

const SpeechRecognition =
  typeof window !== 'undefined'
    ? window.SpeechRecognition || window.webkitSpeechRecognition
    : null

export function ScenarioPicker({ classInfo, initialLevel = 'A1' }) {
  const { t } = useI18n()
  const genericError = t('genericError')
  const [practiceLanguage, setPracticeLanguage] = useState('fr')
  const [selectedId, setSelectedId] = useState('')
  const [scenarios, setScenarios] = useState([])
  const [isScenariosLoading, setIsScenariosLoading] = useState(true)
  const [level, setLevel] = useState(initialLevel)
  const [session, setSession] = useState(null)
  const [messages, setMessages] = useState([])
  const [draft, setDraft] = useState('')
  const [recap, setRecap] = useState(null)
  const [feedback, setFeedback] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [helpSuggestions, setHelpSuggestions] = useState([])
  const [isHelpOpen, setIsHelpOpen] = useState(false)
  const [isListening, setIsListening] = useState(false)
  const [speechError, setSpeechError] = useState('')
  const recognitionRef = useRef(null)
  const [word, setWord] = useState('')
  const [translation, setTranslation] = useState('')
  const [isVoiceEnabled, setIsVoiceEnabled] = useState(false)

  useEffect(() => {
    let active = true
    setIsScenariosLoading(true)
    setFeedback('')

    api.getScenarios(practiceLanguage, classInfo?.id)
      .then((items) => {
        if (active) setScenarios(items)
      })
      .catch((error) => {
        if (active) {
          setScenarios([])
          setFeedback(error.message || genericError)
        }
      })
      .finally(() => {
        if (active) setIsScenariosLoading(false)
      })

    return () => { active = false }
  }, [practiceLanguage, classInfo?.id, genericError])

  const visibleScenarios = scenarios.filter(
    (scenario) => scenario.language === practiceLanguage,
  )
  const selectedScenario = scenarios.find(
    (scenario) => scenario.id === selectedId,
  )

  function chooseScenario(scenario) {
    setSelectedId(scenario.id)
    const order = ['A1', 'A2', 'B1', 'B2']
    if (order.indexOf(level) < order.indexOf(scenario.min_level || 'A1')) {
      setLevel(scenario.min_level || 'A1')
    }
  }

  async function startSession() {
    if (!selectedScenario) return
    setFeedback('')
    setIsLoading(true)

    try {
      const result = await api.startSession({
        scenario_id: selectedScenario.id,
        level,
        assignment_id: null,
      })
      setSession(result)
      setMessages([{ role: 'agent', text: result.opening_message }])
      setRecap(null)
    } catch (error) {
      setFeedback(error.message || t('genericError'))
    } finally {
      setIsLoading(false)
    }
  }

  async function showHelpSuggestions() {
    setFeedback('')
    setIsLoading(true)
    try {
      const result = await api.getHelp(session.session_id)
      setHelpSuggestions(result.suggestions)
    } catch (error) {
      setFeedback(error.message || t('genericError'))
    } finally {
      setIsLoading(false)
    }
  }

  async function translateWord(event) {
    event.preventDefault()
    if (!word.trim()) return
    setFeedback('')
    try {
      const result = await api.translate(session.session_id, {
        word: word.trim(),
        target_lang: selectedScenario.language === 'fr' ? 'en' : 'fr',
      })
      setTranslation(result.translation)
    } catch (error) {
      setFeedback(error.message || t('genericError'))
    }
  }

  function chooseHelpSuggestion(suggestion) {
    setDraft(suggestion)
    setHelpSuggestions([])
  }

  function toggleSpeechRecognition() {
    if (isListening) {
      recognitionRef.current?.stop()
      setIsListening(false)
      return
    }

    if (!SpeechRecognition) {
      setSpeechError(
        practiceLanguage === 'fr'
          ? 'La reconnaissance vocale n’est pas prise en charge par ce navigateur.'
          : 'Speech recognition is not supported by this browser.',
      )
      return
    }

    setSpeechError('')

    const recognition = new SpeechRecognition()
    recognition.lang = practiceLanguage === 'fr' ? 'fr-FR' : 'en-US'
    recognition.continuous = false
    recognition.interimResults = false

    recognition.onresult = (event) => {
      let transcript = ''

      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        if (event.results[i].isFinal) {
          transcript += event.results[i][0].transcript
        }
      }

      if (!transcript.trim()) return

      setDraft((currentDraft) => {
        const existingText = currentDraft.trim()

        return existingText
          ? `${existingText} ${transcript.trim()}`
          : transcript.trim()
      })
    }
    

    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error)

      setSpeechError(`Erreur microphone : ${event.error}`)
      setIsListening(false)
    }

    recognition.onend = () => {
      setIsListening(false)
    }

    recognitionRef.current = recognition
    recognition.start()
  }

  function speakText(text) {
    if (!text || !('speechSynthesis' in window)) return

    window.speechSynthesis.cancel()

    const utterance = new SpeechSynthesisUtterance(text)

    utterance.lang = selectedScenario?.language === 'en' ? 'en-US' : 'fr-FR'

    window.speechSynthesis.speak(utterance)
  }

  async function sendMessage(event) {
    event.preventDefault()
    const text = draft.trim()
    if (!text || !session) return

    setDraft('')
    setFeedback('')
    setMessages((current) => [...current, { role: 'student', text }])
    setIsLoading(true)

    try {
      const result = await api.sendMessage(session.session_id, text)
      setMessages((current) => [...current, { role: 'agent', text: result.reply }])
      
      if (isVoiceEnabled) {
        speakText(result.reply)
      }
    } catch (error) {
      setFeedback(error.message || t('genericError'))
      setDraft(text)
    } finally {
      setIsLoading(false)
    }
  }

  async function endSession() {
    if (!session) return
    setIsLoading(true)

    try {
      setRecap(await api.endSession(session.session_id))
    } catch (error) {
      setFeedback(error.message || t('genericError'))
    } finally {
      setIsLoading(false)
    }
  }

  function resetSession() {
    setSession(null)
    setMessages([])
    setRecap(null)
    setDraft('')
    setHelpSuggestions([])
    setWord('')
    setTranslation('')
    setFeedback('')
  }

  const recapErrors = recap?.errors ?? []

  const grammarErrors = recapErrors.filter(
    (error) => error.type === 'grammar',
  )

  const vocabularyErrors = recapErrors.filter(
    (error) => error.type === 'vocabulary',
  )

  if (recap) {
    return (
      <section className="mt-8 rounded-3xl border border-[#B8CDED] bg-white p-7 shadow-xl shadow-teal-900/5">
        <p className="text-sm font-semibold uppercase tracking-widest text-[#203B63]">
          {t('recap')}
        </p>

        <h2 className="mt-3 text-2xl font-bold text-slate-900">
          {t('recapHeading')}
        </h2>

        <p className="mt-4 leading-7 text-slate-700">
          {recap.summary}
        </p>

        <p className="mt-3 rounded-2xl bg-[#F0F4FA] p-4 text-[#203B63]">
          {recap.encouragement}
        </p>

        <h3 className="mt-6 font-semibold text-slate-900">
          {t('strengths')}
        </h3>

        <ul className="mt-2 list-inside list-disc space-y-1 text-slate-700">
          {(recap.strengths ?? []).map((item, index) => (
            <li key={`${item}-${index}`}>{item}</li>
          ))}
        </ul>

        <h3 className="mt-6 font-semibold text-slate-900">
          {t('grammarErrors')}
        </h3>

        {grammarErrors.length === 0 ? (
          <p className="mt-2 text-sm text-slate-600">
            {t('noErrors')}
          </p>
        ) : (
          <div className="mt-3 space-y-3">
            {grammarErrors.map((error, index) => (
              <article
                className="rounded-2xl border border-slate-200 p-4"
                key={`grammar-${index}`}
              >
                <p className="text-sm font-semibold text-slate-800">
                  {t('original')}
                </p>
                <p className="mt-1 text-slate-700">{error.original}</p>

                <p className="mt-3 text-sm font-semibold text-slate-800">
                  {t('correction')}
                </p>
                <p className="mt-1 text-slate-700">{error.correction}</p>

                <p className="mt-3 text-sm font-semibold text-slate-800">
                  {t('explanation')}
                </p>
                <p className="mt-1 text-slate-600">{error.explanation}</p>
              </article>
            ))}
          </div>
        )}

        <h3 className="mt-6 font-semibold text-slate-900">
          {t('vocabularyErrors')}
        </h3>

        {vocabularyErrors.length === 0 ? (
          <p className="mt-2 text-sm text-slate-600">
            {t('noErrors')}
          </p>
        ) : (
          <div className="mt-3 space-y-3">
            {vocabularyErrors.map((error, index) => (
              <article
                className="rounded-2xl border border-slate-200 p-4"
                key={`vocabulary-${index}`}
              >
                <p className="text-sm font-semibold text-slate-800">
                  {t('original')}
                </p>
                <p className="mt-1 text-slate-700">{error.original}</p>

                <p className="mt-3 text-sm font-semibold text-slate-800">
                  {t('correction')}
                </p>
                <p className="mt-1 text-slate-700">{error.correction}</p>

                <p className="mt-3 text-sm font-semibold text-slate-800">
                  {t('explanation')}
                </p>
                <p className="mt-1 text-slate-600">{error.explanation}</p>
              </article>
            ))}
          </div>
        )}

        <h3 className="mt-6 font-semibold text-slate-900">
          {t('tips')}
        </h3>

        <ul className="mt-2 list-inside list-disc space-y-1 text-slate-700">
          {(recap.tips ?? []).map((item, index) => (
            <li key={`${item}-${index}`}>{item}</li>
          ))}
        </ul>

        <button
          className="mt-7 rounded-xl border border-[#203B63] bg-white px-5 py-3 font-semibold text-[#203B63] transition-colors hover:bg-[#203B63] hover:text-white"
          onClick={resetSession}
          type="button"
        >
          {t('retry')}
        </button>
      </section>
    )
  }

  if (session) {
    return (
      <section className="mt-8 rounded-3xl border border-[#B8CDED] bg-white p-6 shadow-xl shadow-teal-900/5 sm:p-8">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-slate-900">
              {session.scenario?.title || selectedScenario?.title}
            </h2>
            <p className="mt-1 text-sm text-slate-600">
              {t('sessionDetails', { level, name: classInfo.name })}
            </p>
          </div>
          <button
            className="rounded-xl border border-slate-200 px-4 py-2 text-sm font-semibold text-[#203B63] transition-colors hover:border-[#203B63] hover:bg-[#203B63] hover:text-white"
            disabled={isLoading}
            onClick={endSession}
            type="button"
          >
            {t('endSession')}
          </button>
        </div>

        <div aria-live="polite" className="mt-6 min-h-64 space-y-4 rounded-2xl bg-slate-50 p-4">
          {messages.map((message, index) => (
            <p
              className={`max-w-[85%] rounded-2xl p-4 leading-6 ${
                message.role === 'student'
                  ? 'chat-student ms-auto bg-[#203B63] text-white'
                  : 'chat-agent me-auto bg-white text-slate-800 shadow-sm'
              }`}
              key={`${message.role}-${index}`}
            >
              {message.text}
            </p>
          ))}
          {isLoading && (
            <p className="text-sm text-slate-500">{t('thinking')}</p>
          )}
        </div>

        <div className="mt-4 flex flex-wrap gap-3">
          <button
            className="rounded-xl border border-[#203B63] bg-white px-4 py-2 text-sm font-semibold text-[#203B63] transition-colors hover:bg-[#203B63] hover:text-white"
            onClick={() => {
              if (isVoiceEnabled) {
                window.speechSynthesis.cancel()
              }

              setIsVoiceEnabled((enabled) => !enabled)
            }}
            type="button"
          >
            {isVoiceEnabled ? t('voiceOff') : t('voiceOn')}
          </button>

          <button
            className="rounded-xl border border-[#203B63] bg-white px-4 py-2 text-sm font-semibold text-[#203B63] transition-colors hover:bg-[#203B63] hover:text-white"
            disabled={!messages.some((message) => message.role === 'agent')}
            onClick={() => {
              const lastAgentMessage = [...messages]
                .reverse()
                .find((message) => message.role === 'agent')

              if (lastAgentMessage) {
                speakText(lastAgentMessage.text)
              }
            }}
            type="button"
          >
            {t('replay')}
          </button>
        </div>

        <div className="mt-4">
          <button
            className="rounded-xl border border-[#203B63] bg-white px-4 py-2 text-sm font-semibold text-[#203B63] transition-colors hover:bg-[#203B63] hover:text-white"
            disabled={isLoading}
            onClick={() => {
              showHelpSuggestions()
              setIsHelpOpen(true)
            }}
            type="button"
          >
            {t('helpMe')}
          </button>

          {isHelpOpen && helpSuggestions.length > 0 && (
            <div className="mt-3 grid gap-2 sm:grid-cols-3">
              {helpSuggestions.map((suggestion) => (
                <button
                  className="rounded-xl border border-slate-200 bg-white px-3 py-3 text-left text-sm text-slate-700 transition-colors hover:border-[#203B63] hover:bg-[#203B63] hover:text-white"
                  key={suggestion}
                  onClick={() => {
                    chooseHelpSuggestion(suggestion)
                    setIsHelpOpen(false)
                  }}
                  type="button"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          )}
        </div>

        <form className="mt-4 flex gap-3" onSubmit={translateWord}>
          <input className="min-w-0 flex-1 rounded-xl border border-slate-200 px-4 py-2" maxLength={100} onChange={(e) => setWord(e.target.value)} placeholder={selectedScenario?.language === 'en' ? 'Word to translate' : 'Mot à traduire'} value={word} />
          <button className="rounded-xl border border-[#203B63] px-4 py-2 text-sm font-semibold text-[#203B63]" type="submit">FR ⇄ EN</button>
        </form>
        {translation && <p className="mt-2 text-sm text-slate-700">{translation}</p>}

        <form className="mt-4 flex gap-3" onSubmit={sendMessage}>
          <input
            className="min-w-0 flex-1 rounded-xl border border-slate-200 px-4 py-3"
            maxLength={500}
            onChange={(event) => setDraft(event.target.value)}
            placeholder={t('messagePlaceholder')}
            value={draft}
          />

          <button
            className={`rounded-xl border px-4 py-3 font-semibold transition-colors ${
              isListening
                ? 'border-[#203B63] bg-[#203B63] text-white'
                : 'border-slate-200 bg-white text-[#203B63] hover:border-[#203B63] hover:bg-[#203B63] hover:text-white'
            }`}
            disabled={isLoading}
            onClick={toggleSpeechRecognition}
            title={
              isListening
                ? practiceLanguage === 'fr'
                  ? 'Arrêter le microphone'
                  : 'Stop microphone'
                : practiceLanguage === 'fr'
                  ? 'Utiliser le microphone'
                  : 'Use microphone'
            }
            type="button"
          >
            {isListening ? '■' : '🎙️'}
          </button>

          <button
            className="rounded-xl bg-[#203B63] px-5 py-3 font-semibold text-white disabled:opacity-50"
            disabled={isLoading || !draft.trim()}
            type="submit"
          >
            {t('send')}
          </button>
        </form>

        {speechError && (
          <p aria-live="polite" className="mt-2 text-sm text-red-600">
            {speechError}
          </p>
        )}
      </section>
    )
  }

  return (
    <section className="mt-8 rounded-3xl border border-[#B8CDED] bg-white p-7 shadow-xl shadow-teal-900/5">
      <p className="text-sm font-semibold uppercase tracking-widest text-[#203B63]">
        {classInfo.name}
      </p>
      <h2 className="mt-3 text-2xl font-bold text-slate-900">{t('chooseScenario')}</h2>
      <p className="mt-2 text-slate-600">{t('scenarioHint')}</p>

      <div className="mt-6 flex gap-3">
        <button
          className={`rounded-full px-4 py-2 text-sm font-semibold ${
            practiceLanguage === 'fr' ? 'bg-[#203B63] text-white' : 'bg-slate-100 text-slate-700'
          }`}
          onClick={() => {
            setPracticeLanguage('fr')
            setSelectedId('')
          }}
          type="button"
        >
          {t('frenchPractice')}
        </button>
        <button
          className={`rounded-full px-4 py-2 text-sm font-semibold ${
            practiceLanguage === 'en' ? 'bg-[#203B63] text-white' : 'bg-slate-100 text-slate-700'
          }`}
          onClick={() => {
            setPracticeLanguage('en')
            setSelectedId('')
          }}
          type="button"
        >
          {t('englishPractice')}
        </button>
      </div>

      {isScenariosLoading ? (
        <p className="mt-5 text-sm text-slate-500">{t('loading')}</p>
      ) : visibleScenarios.length === 0 ? (
        <p className="mt-5 rounded-xl bg-slate-50 p-4 text-sm text-slate-600">{t('noScenarios')}</p>
      ) : (
      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        {visibleScenarios.map((scenario) => (
          <button
            aria-pressed={selectedId === scenario.id}
            className={`rounded-2xl border p-4 text-start ${
              selectedId === scenario.id
                ? 'border-[#6F9BD2] bg-[#F0F4FA]'
                : 'border-slate-200 bg-white hover:border-[#9DBAE0]'
            }`}
            key={scenario.id}
            onClick={() => chooseScenario(scenario)}
            type="button"
          >
            <span className="block font-semibold text-slate-900">{scenario.title}</span>
            <span className="mt-1 block text-sm text-slate-600">{scenario.description}</span>
            <span className="mt-3 block text-xs font-medium text-[#203B63]">
              {t('recommended', { level: scenario.min_level || 'A1' })}
            </span>
          </button>
        ))}
      </div>
      )}

      <label className="mt-6 block text-sm font-semibold" htmlFor="level">
        {t('yourLevel')}
      </label>
      <select
        className="mt-2 w-full max-w-xs rounded-xl border border-slate-200 bg-white px-4 py-3"
        id="level"
        onChange={(event) => setLevel(event.target.value)}
        value={level}
      >
        {LEVELS.map((item) => (
          <option
            key={item}
            value={item}
            disabled={Boolean(selectedScenario) && ['A1', 'A2', 'B1', 'B2'].indexOf(item) < ['A1', 'A2', 'B1', 'B2'].indexOf(selectedScenario.min_level || 'A1')}
          >
            {item}
          </option>
        ))}
      </select>

      <button
        className="mt-6 rounded-xl bg-[#203B63] px-5 py-3 font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
        disabled={!selectedId || !selectedScenario || isLoading || isScenariosLoading}
        onClick={startSession}
        type="button"
      >
        {isLoading ? t('loading') : t('start')}
      </button>

      {feedback && (
        <p aria-live="polite" className="mt-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-900">
          {feedback}
        </p>
      )}
    </section>
  )
}
