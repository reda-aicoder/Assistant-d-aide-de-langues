import { useState } from 'react'
import {
  Alert,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native'

const LANGUAGES = ['Français', 'English']
const LEVELS = ['A1', 'A2', 'B1', 'B2']

const SCENARIOS = [
  {
    id: 'daily',
    title: 'Vie quotidienne',
    description: 'Parler de ta journée et de tes habitudes.',
    prompt: 'Salut ! Comment s’est passée ta journée ?',
  },
  {
    id: 'travel',
    title: 'Voyage',
    description: 'Préparer un voyage et demander son chemin.',
    prompt: 'Bonjour ! Où aimerais-tu voyager et pourquoi ?',
  },
  {
    id: 'school',
    title: 'Études',
    description: 'Parler de tes études et de tes projets.',
    prompt: 'Qu’est-ce que tu étudies en ce moment ?',
  },
  {
    id: 'work',
    title: 'Travail',
    description: 'S’entraîner aux conversations professionnelles.',
    prompt: 'Bonjour ! Peux-tu te présenter en quelques phrases ?',
  },
]

const INITIAL_MESSAGES = [
  {
    id: 1,
    sender: 'assistant',
    text: 'Bonjour ! On va pratiquer ensemble. Réponds avec quelques phrases.',
  },
]

export default function App() {
  const [screen, setScreen] = useState('welcome')
  const [authMode, setAuthMode] = useState('login')

  const [language, setLanguage] = useState('Français')
  const [level, setLevel] = useState('A1')

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [consent, setConsent] = useState(false)

  const [user, setUser] = useState(null)
  const [selectedScenario, setSelectedScenario] = useState(null)
  const [messages, setMessages] = useState(INITIAL_MESSAGES)
  const [draft, setDraft] = useState('')
  const [lastAnswer, setLastAnswer] = useState('')
  const [feedback, setFeedback] = useState('')

  const isRegister = authMode === 'register'

  function showScreen(nextScreen) {
    setFeedback('')
    setScreen(nextScreen)
  }

  function handleAuth() {
    setFeedback('')

    if (!email.trim() || !password.trim()) {
      setFeedback('Veuillez remplir tous les champs obligatoires.')
      return
    }

    if (isRegister && !name.trim()) {
      setFeedback('Veuillez saisir votre nom.')
      return
    }

    if (password.length < 8) {
      setFeedback('Le mot de passe doit contenir au moins 8 caractères.')
      return
    }

    if (isRegister && !consent) {
      setFeedback('Veuillez confirmer votre consentement.')
      return
    }

    // Connexion locale de démonstration, sans backend.
    setUser({
      name: isRegister ? name.trim() : email.split('@')[0],
      email: email.trim(),
    })
    showScreen('home')
  }

  function handleLogout() {
    setUser(null)
    setSelectedScenario(null)
    setMessages(INITIAL_MESSAGES)
    setDraft('')
    showScreen('welcome')
  }

  function openScenario(scenario) {
    setSelectedScenario(scenario)
    setMessages([
      {
        id: 1,
        sender: 'assistant',
        text: scenario.prompt,
      },
    ])
    setDraft('')
    showScreen('conversation')
  }

  function sendMessage() {
    const text = draft.trim()

    if (!text) return

    const userMessage = {
      id: Date.now(),
      sender: 'user',
      text,
    }

    setMessages((current) => [...current, userMessage])
    setLastAnswer(text)
    setDraft('')

    // Réponse de démonstration : à remplacer par la réponse du backend.
    setTimeout(() => {
      setMessages((current) => [
        ...current,
        {
          id: Date.now() + 1,
          sender: 'assistant',
          text: 'Merci pour ta réponse ! Continue à développer ton idée avec une ou deux phrases supplémentaires.',
        },
      ])
    }, 350)
  }

  function askForHelp() {
    setFeedback(
      'Conseil : commence par une phrase simple, puis ajoute un détail ou un exemple.',
    )
  }

  function finishSession() {
    showScreen('recap')
  }

  function startNewSession() {
    setSelectedScenario(null)
    setMessages(INITIAL_MESSAGES)
    setLastAnswer('')
    showScreen('scenarios')
  }

  return (
    <KeyboardAvoidingView
      style={styles.app}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
    >
      <StatusBar barStyle="dark-content" backgroundColor={COLORS.background} />

      <View style={styles.topBar}>
        <Pressable onPress={() => showScreen(user ? 'home' : 'welcome')}>
          <Text style={styles.brand}>Parlo</Text>
        </Pressable>

        {user ? (
          <Pressable
            accessibilityLabel="Ouvrir le profil"
            onPress={() => showScreen('profile')}
            style={styles.profileButton}
          >
            <Text style={styles.profileButtonText}>
              {user.name?.charAt(0)?.toUpperCase() || 'P'}
            </Text>
          </Pressable>
        ) : (
          <Text style={styles.topBarCaption}>Apprendre en confiance</Text>
        )}
      </View>

      <ScrollView
        contentContainerStyle={styles.scrollContent}
        keyboardShouldPersistTaps="handled"
      >
        <View style={styles.container}>
          {screen === 'welcome' && (
            <>
              <View style={styles.hero}>
                <Text style={styles.eyebrow}>
                  ASSISTANT D’AIDE EN LANGUES
                </Text>
                <Text style={styles.heroTitle}>
                  Ose parler et progresse à ton rythme.
                </Text>
                <Text style={styles.heroDescription}>
                  Entraîne-toi avec des conversations guidées, sans jugement.
                </Text>
              </View>

              <View style={styles.card}>
                <Text style={styles.sectionTitle}>
                  Choisis ta langue de pratique
                </Text>

                <View style={styles.optionRow}>
                  {LANGUAGES.map((item) => (
                    <ChoiceButton
                      key={item}
                      label={item}
                      selected={language === item}
                      onPress={() => setLanguage(item)}
                    />
                  ))}
                </View>

                <Text style={[styles.sectionTitle, styles.sectionSpacing]}>
                  Ton niveau
                </Text>

                <View style={styles.levelRow}>
                  {LEVELS.map((item) => (
                    <ChoiceButton
                      key={item}
                      label={item}
                      selected={level === item}
                      onPress={() => setLevel(item)}
                    />
                  ))}
                </View>

                <PrimaryButton
                  label="Continuer"
                  onPress={() => {
                    setAuthMode('login')
                    showScreen('auth')
                  }}
                />
              </View>

              <Text style={styles.footer}>
                Un espace encourageant et sans jugement.
              </Text>
            </>
          )}

          {screen === 'auth' && (
            <View style={styles.card}>
              <Text style={styles.eyebrow}>TON PARCOURS COMMENCE ICI</Text>
              <Text style={styles.pageTitle}>
                {isRegister ? 'Créer un compte' : 'Content de te revoir'}
              </Text>
              <Text style={styles.bodyText}>
                Langue : {language} · Niveau : {level}
              </Text>

              <View style={styles.tabRow}>
                <TabButton
                  label="Connexion"
                  selected={!isRegister}
                  onPress={() => {
                    setAuthMode('login')
                    setFeedback('')
                  }}
                />
                <TabButton
                  label="Inscription"
                  selected={isRegister}
                  onPress={() => {
                    setAuthMode('register')
                    setFeedback('')
                  }}
                />
              </View>

              {isRegister && (
                <Field
                  label="Nom complet"
                  value={name}
                  onChangeText={setName}
                  placeholder="Ton nom"
                  autoCapitalize="words"
                />
              )}

              <Field
                label="Adresse e-mail"
                value={email}
                onChangeText={setEmail}
                placeholder="exemple@email.com"
                keyboardType="email-address"
                autoCapitalize="none"
                autoCorrect={false}
              />

              <Field
                label="Mot de passe"
                value={password}
                onChangeText={setPassword}
                placeholder="8 caractères minimum"
                secureTextEntry
                autoCapitalize="none"
              />

              {isRegister && (
                <Pressable
                  onPress={() => setConsent((value) => !value)}
                  style={styles.consentRow}
                >
                  <View
                    style={[
                      styles.checkbox,
                      consent && styles.checkboxSelected,
                    ]}
                  >
                    {consent && <Text style={styles.checkmark}>✓</Text>}
                  </View>
                  <Text style={styles.consentText}>
                    J’accepte que mes données soient utilisées pour suivre ma
                    progression.
                  </Text>
                </Pressable>
              )}

              {feedback !== '' && <Feedback text={feedback} />}

              <PrimaryButton
                label={isRegister ? 'Créer mon compte' : 'Se connecter'}
                onPress={handleAuth}
              />

              <SecondaryButton
                label="Retour"
                onPress={() => showScreen('welcome')}
              />
            </View>
          )}

          {screen === 'home' && user && (
            <>
              <View style={styles.welcomeBlock}>
                <Text style={styles.eyebrow}>ESPACE APPRENANT</Text>
                <Text style={styles.pageTitle}>
                  Bonjour, {user.name} !
                </Text>
                <Text style={styles.bodyText}>
                  Prêt à pratiquer aujourd’hui ?
                </Text>
              </View>

              <View style={styles.infoCard}>
                <Text style={styles.infoLabel}>Ta langue</Text>
                <Text style={styles.infoValue}>{language}</Text>
                <Text style={styles.infoLabel}>Ton niveau</Text>
                <Text style={styles.infoValue}>{level}</Text>
              </View>

              <PrimaryButton
                label="Commencer une session"
                onPress={() => showScreen('scenarios')}
              />

              <Text style={[styles.sectionTitle, styles.sectionSpacing]}>
                Ton espace
              </Text>

              <MenuCard
                title="Mes conversations"
                description="Choisis un scénario et entraîne-toi."
                onPress={() => showScreen('scenarios')}
              />
              <MenuCard
                title="Mon récapitulatif"
                description="Retrouve ta dernière réponse et les conseils."
                onPress={() => showScreen('recap')}
              />
              <MenuCard
                title="Mon profil"
                description="Consulte tes préférences."
                onPress={() => showScreen('profile')}
              />
            </>
          )}

          {screen === 'scenarios' && (
            <>
              <Text style={styles.eyebrow}>ENTRAÎNEMENT</Text>
              <Text style={styles.pageTitle}>Choisis un scénario</Text>
              <Text style={styles.bodyText}>
                Sélectionne une situation pour commencer à parler.
              </Text>

              {SCENARIOS.map((scenario) => (
                <MenuCard
                  key={scenario.id}
                  title={scenario.title}
                  description={scenario.description}
                  onPress={() => openScenario(scenario)}
                />
              ))}

              <SecondaryButton
                label="Retour à l’accueil"
                onPress={() => showScreen('home')}
              />
            </>
          )}

          {screen === 'conversation' && selectedScenario && (
            <>
              <Text style={styles.eyebrow}>CONVERSATION GUIDÉE</Text>
              <Text style={styles.pageTitle}>{selectedScenario.title}</Text>
              <Text style={styles.bodyText}>
                Niveau {level} · {language}
              </Text>

              <View style={styles.chatBox}>
                {messages.map((message) => (
                  <View
                    key={message.id}
                    style={[
                      styles.messageBubble,
                      message.sender === 'user'
                        ? styles.userBubble
                        : styles.assistantBubble,
                    ]}
                  >
                    <Text
                      style={[
                        styles.messageText,
                        message.sender === 'user' &&
                          styles.userMessageText,
                      ]}
                    >
                      {message.text}
                    </Text>
                  </View>
                ))}
              </View>

              <View style={styles.inputRow}>
                <TextInput
                  value={draft}
                  onChangeText={setDraft}
                  placeholder="Écris ta réponse..."
                  style={styles.chatInput}
                  multiline
                />
                <Pressable onPress={sendMessage} style={styles.sendButton}>
                  <Text style={styles.sendButtonText}>Envoyer</Text>
                </Pressable>
              </View>

              <SecondaryButton
                label="Aide-moi à répondre"
                onPress={askForHelp}
              />

              {feedback !== '' && <Feedback text={feedback} />}

              <PrimaryButton
                label="Terminer la session"
                onPress={finishSession}
              />
            </>
          )}

          {screen === 'recap' && (
            <View style={styles.card}>
              <Text style={styles.eyebrow}>RÉCAPITULATIF</Text>
              <Text style={styles.pageTitle}>Bien joué !</Text>
              <Text style={styles.bodyText}>
                Voici un aperçu de ta dernière session.
              </Text>

              <View style={styles.recapPanel}>
                <Text style={styles.infoLabel}>Langue pratiquée</Text>
                <Text style={styles.infoValue}>{language}</Text>

                <Text style={[styles.infoLabel, styles.recapSpacing]}>
                  Niveau
                </Text>
                <Text style={styles.infoValue}>{level}</Text>

                <Text style={[styles.infoLabel, styles.recapSpacing]}>
                  Ta dernière réponse
                </Text>
                <Text style={styles.recapAnswer}>
                  {lastAnswer || 'Aucune réponse enregistrée pour le moment.'}
                </Text>
              </View>

              <Text style={styles.bodyText}>
                Conseil : essaie d’ajouter un détail ou un exemple à tes
                prochaines réponses.
              </Text>

              <PrimaryButton
                label="Nouvelle session"
                onPress={startNewSession}
              />
              <SecondaryButton
                label="Retour à l’accueil"
                onPress={() => showScreen('home')}
              />
            </View>
          )}

          {screen === 'profile' && user && (
            <View style={styles.card}>
              <Text style={styles.eyebrow}>MON PROFIL</Text>
              <Text style={styles.pageTitle}>{user.name}</Text>
              <Text style={styles.bodyText}>{user.email}</Text>

              <View style={styles.infoCard}>
                <Text style={styles.infoLabel}>Langue de pratique</Text>
                <Text style={styles.infoValue}>{language}</Text>
                <Text style={styles.infoLabel}>Niveau</Text>
                <Text style={styles.infoValue}>{level}</Text>
              </View>

              <Text style={styles.sectionTitle}>Modifier mes préférences</Text>

              <Text style={styles.fieldLabel}>Langue</Text>
              <View style={styles.optionRow}>
                {LANGUAGES.map((item) => (
                  <ChoiceButton
                    key={item}
                    label={item}
                    selected={language === item}
                    onPress={() => setLanguage(item)}
                  />
                ))}
              </View>

              <Text style={styles.fieldLabel}>Niveau</Text>
              <View style={styles.levelRow}>
                {LEVELS.map((item) => (
                  <ChoiceButton
                    key={item}
                    label={item}
                    selected={level === item}
                    onPress={() => setLevel(item)}
                  />
                ))}
              </View>

              <SecondaryButton
                label="Retour à l’accueil"
                onPress={() => showScreen('home')}
              />
              <Pressable onPress={handleLogout} style={styles.logoutButton}>
                <Text style={styles.logoutText}>Se déconnecter</Text>
              </Pressable>
            </View>
          )}
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  )
}

function ChoiceButton({ label, selected, onPress }) {
  return (
    <Pressable
      onPress={onPress}
      style={[
        styles.choiceButton,
        selected && styles.choiceButtonSelected,
      ]}
    >
      <Text
        style={[
          styles.choiceText,
          selected && styles.choiceTextSelected,
        ]}
      >
        {label}
      </Text>
    </Pressable>
  )
}

function PrimaryButton({ label, onPress }) {
  return (
    <Pressable onPress={onPress} style={styles.primaryButton}>
      <Text style={styles.primaryButtonText}>{label}</Text>
    </Pressable>
  )
}

function SecondaryButton({ label, onPress }) {
  return (
    <Pressable onPress={onPress} style={styles.secondaryButton}>
      <Text style={styles.secondaryButtonText}>{label}</Text>
    </Pressable>
  )
}

function TabButton({ label, selected, onPress }) {
  return (
    <Pressable
      onPress={onPress}
      style={[styles.tabButton, selected && styles.tabButtonSelected]}
    >
      <Text style={[styles.tabText, selected && styles.tabTextSelected]}>
        {label}
      </Text>
    </Pressable>
  )
}

function Field({
  label,
  value,
  onChangeText,
  placeholder,
  secureTextEntry,
  keyboardType,
  autoCapitalize,
  autoCorrect,
}) {
  return (
    <View style={styles.fieldContainer}>
      <Text style={styles.fieldLabel}>{label}</Text>
      <TextInput
        value={value}
        onChangeText={onChangeText}
        placeholder={placeholder}
        style={styles.input}
        secureTextEntry={secureTextEntry}
        keyboardType={keyboardType}
        autoCapitalize={autoCapitalize}
        autoCorrect={autoCorrect}
      />
    </View>
  )
}

function MenuCard({ title, description, onPress }) {
  return (
    <Pressable onPress={onPress} style={styles.menuCard}>
      <View style={styles.menuCardText}>
        <Text style={styles.menuTitle}>{title}</Text>
        <Text style={styles.menuDescription}>{description}</Text>
      </View>
      <Text style={styles.menuArrow}>›</Text>
    </Pressable>
  )
}

function Feedback({ text }) {
  return (
    <View style={styles.feedback}>
      <Text style={styles.feedbackText}>{text}</Text>
    </View>
  )
}

const COLORS = {
  background: '#F8FAFC',
  navy: '#203B63',
  text: '#172B36',
  muted: '#526773',
  border: '#B8CDED',
  light: '#F1F5F9',
  white: '#FFFFFF',
}

const styles = StyleSheet.create({
  app: {
    flex: 1,
    backgroundColor: COLORS.background,
  },
  topBar: {
    width: '100%',
    maxWidth: 680,
    alignSelf: 'center',
    paddingHorizontal: 24,
    paddingTop: 10,
    paddingBottom: 14,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  brand: {
    color: COLORS.navy,
    fontSize: 34,
    fontWeight: '800',
  },
  topBarCaption: {
    color: COLORS.muted,
    fontSize: 12,
  },
  profileButton: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: COLORS.navy,
    alignItems: 'center',
    justifyContent: 'center',
  },
  profileButtonText: {
    color: COLORS.white,
    fontSize: 18,
    fontWeight: '800',
  },
  scrollContent: {
    flexGrow: 1,
    paddingBottom: 32,
  },
  container: {
    width: '100%',
    maxWidth: 680,
    alignSelf: 'center',
    paddingHorizontal: 24,
    paddingBottom: 28,
  },
  hero: {
    marginTop: 24,
    marginBottom: 34,
  },
  eyebrow: {
    color: COLORS.navy,
    fontSize: 13,
    fontWeight: '800',
    letterSpacing: 1.8,
    lineHeight: 21,
  },
  heroTitle: {
    color: COLORS.text,
    fontSize: 37,
    fontWeight: '800',
    lineHeight: 47,
    marginTop: 22,
  },
  heroDescription: {
    color: COLORS.muted,
    fontSize: 18,
    lineHeight: 28,
    marginTop: 20,
  },
  card: {
    backgroundColor: COLORS.white,
    borderColor: COLORS.border,
    borderWidth: 1.5,
    borderRadius: 28,
    padding: 22,
  },
  sectionTitle: {
    color: COLORS.text,
    fontSize: 20,
    fontWeight: '700',
    lineHeight: 28,
  },
  sectionSpacing: {
    marginTop: 32,
    marginBottom: 16,
  },
  optionRow: {
    flexDirection: 'row',
    gap: 12,
    marginTop: 22,
  },
  levelRow: {
    flexDirection: 'row',
    gap: 8,
    marginTop: 18,
  },
  choiceButton: {
    flex: 1,
    minHeight: 58,
    paddingHorizontal: 6,
    borderRadius: 17,
    borderWidth: 1.5,
    borderColor: '#D1D5DB',
    backgroundColor: COLORS.white,
    alignItems: 'center',
    justifyContent: 'center',
  },
  choiceButtonSelected: {
    backgroundColor: COLORS.navy,
    borderColor: COLORS.navy,
  },
  choiceText: {
    color: COLORS.muted,
    fontSize: 16,
    fontWeight: '700',
  },
  choiceTextSelected: {
    color: COLORS.white,
  },
  primaryButton: {
    minHeight: 62,
    borderRadius: 18,
    backgroundColor: COLORS.navy,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 18,
    marginTop: 24,
  },
  primaryButtonText: {
    color: COLORS.white,
    fontSize: 17,
    fontWeight: '800',
    textAlign: 'center',
  },
  secondaryButton: {
    minHeight: 56,
    borderRadius: 17,
    borderWidth: 1.5,
    borderColor: COLORS.navy,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 18,
    marginTop: 14,
  },
  secondaryButtonText: {
    color: COLORS.navy,
    fontSize: 16,
    fontWeight: '700',
  },
  footer: {
    color: COLORS.muted,
    fontSize: 15,
    lineHeight: 24,
    textAlign: 'center',
    marginTop: 30,
  },
  pageTitle: {
    color: COLORS.text,
    fontSize: 29,
    fontWeight: '800',
    lineHeight: 37,
    marginTop: 12,
  },
  bodyText: {
    color: COLORS.muted,
    fontSize: 15,
    lineHeight: 24,
    marginTop: 10,
  },
  tabRow: {
    flexDirection: 'row',
    backgroundColor: COLORS.light,
    borderRadius: 13,
    padding: 4,
    marginTop: 24,
    marginBottom: 18,
  },
  tabButton: {
    flex: 1,
    minHeight: 46,
    borderRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  tabButtonSelected: {
    backgroundColor: COLORS.white,
  },
  tabText: {
    color: COLORS.muted,
    fontSize: 14,
    fontWeight: '600',
  },
  tabTextSelected: {
    color: COLORS.navy,
  },
  fieldContainer: {
    marginTop: 16,
  },
  fieldLabel: {
    color: COLORS.text,
    fontSize: 14,
    fontWeight: '700',
    marginBottom: 8,
  },
  input: {
    minHeight: 54,
    borderWidth: 1.5,
    borderColor: COLORS.border,
    borderRadius: 13,
    backgroundColor: COLORS.white,
    paddingHorizontal: 15,
    paddingVertical: 12,
    fontSize: 16,
    color: COLORS.text,
  },
  consentRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 10,
    marginTop: 18,
  },
  checkbox: {
    width: 22,
    height: 22,
    borderWidth: 1.5,
    borderColor: COLORS.border,
    borderRadius: 5,
    alignItems: 'center',
    justifyContent: 'center',
  },
  checkboxSelected: {
    backgroundColor: COLORS.navy,
    borderColor: COLORS.navy,
  },
  checkmark: {
    color: COLORS.white,
    fontWeight: '800',
  },
  consentText: {
    flex: 1,
    color: COLORS.muted,
    fontSize: 13,
    lineHeight: 20,
  },
  feedback: {
    backgroundColor: '#FEF3C7',
    borderRadius: 12,
    padding: 13,
    marginTop: 16,
  },
  feedbackText: {
    color: '#92400E',
    fontSize: 14,
    lineHeight: 21,
  },
  welcomeBlock: {
    marginTop: 20,
    marginBottom: 20,
  },
  infoCard: {
    backgroundColor: COLORS.white,
    borderColor: COLORS.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 18,
    marginBottom: 18,
  },
  infoLabel: {
    color: COLORS.muted,
    fontSize: 14,
    marginBottom: 5,
  },
  infoValue: {
    color: COLORS.navy,
    fontSize: 19,
    fontWeight: '800',
    marginBottom: 14,
  },
  menuCard: {
    backgroundColor: COLORS.white,
    borderColor: COLORS.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 18,
    marginTop: 12,
    flexDirection: 'row',
    alignItems: 'center',
  },
  menuCardText: {
    flex: 1,
  },
  menuTitle: {
    color: COLORS.text,
    fontSize: 17,
    fontWeight: '700',
  },
  menuDescription: {
    color: COLORS.muted,
    fontSize: 14,
    lineHeight: 21,
    marginTop: 6,
  },
  menuArrow: {
    color: COLORS.navy,
    fontSize: 30,
    marginLeft: 12,
  },
  chatBox: {
    backgroundColor: COLORS.white,
    borderColor: COLORS.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 12,
    marginTop: 22,
  },
  messageBubble: {
    maxWidth: '90%',
    borderRadius: 15,
    padding: 13,
    marginVertical: 6,
  },
  assistantBubble: {
    alignSelf: 'flex-start',
    backgroundColor: COLORS.light,
  },
  userBubble: {
    alignSelf: 'flex-end',
    backgroundColor: COLORS.navy,
  },
  messageText: {
    color: COLORS.text,
    fontSize: 15,
    lineHeight: 22,
  },
  userMessageText: {
    color: COLORS.white,
  },
  inputRow: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    gap: 8,
    marginTop: 14,
  },
  chatInput: {
    flex: 1,
    minHeight: 52,
    maxHeight: 120,
    borderWidth: 1.5,
    borderColor: COLORS.border,
    borderRadius: 14,
    backgroundColor: COLORS.white,
    paddingHorizontal: 13,
    paddingVertical: 12,
    color: COLORS.text,
    fontSize: 15,
  },
  sendButton: {
    minHeight: 52,
    paddingHorizontal: 14,
    borderRadius: 14,
    backgroundColor: COLORS.navy,
    alignItems: 'center',
    justifyContent: 'center',
  },
  sendButtonText: {
    color: COLORS.white,
    fontWeight: '700',
  },
  recapPanel: {
    backgroundColor: COLORS.light,
    borderRadius: 16,
    padding: 16,
    marginTop: 22,
    marginBottom: 18,
  },
  recapSpacing: {
    marginTop: 12,
  },
  recapAnswer: {
    color: COLORS.text,
    fontSize: 15,
    lineHeight: 23,
  },
  logoutButton: {
    alignItems: 'center',
    paddingVertical: 18,
  },
  logoutText: {
    color: '#B42318',
    fontSize: 15,
    fontWeight: '700',
  },
})