import { createContext, useContext, useEffect, useState } from 'react'
import { createApiClient } from '../shared/api/client.js'
import { mockAuthRequest } from '../shared/mocks/auth.js'
import {
  Alert,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text as NativeText,
  TextInput,
  View,
} from 'react-native'

const LEVELS = ['A1', 'A2', 'B1', 'B2']
const LocaleContext = createContext('fr')
let accessToken = null
let expireMobileSession = () => {}
const api = createApiClient({
  baseUrl: process.env.EXPO_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000/api/v1',
  getToken: () => accessToken,
  onUnauthorized: () => { accessToken = null; expireMobileSession() },
  useMock: process.env.EXPO_PUBLIC_USE_MOCK === 'true',
  mockRequest: mockAuthRequest,
})

const TRANSLATIONS = {
  en: {
    'Ta session a expiré. Connecte-toi à nouveau.': 'Your session expired. Please sign in again.',
    'Chargement…': 'Loading…', 'Nom du groupe': 'Class name', 'Code :': 'Code:', 'Mot à traduire': 'Word to translate', 'Traduire': 'Translate',
    'Apprendre en confiance': 'Learn with confidence',
    'PERSONNALISATION': 'PERSONALIZATION',
    'Prépare ton apprentissage.': 'Get ready to learn.',
    'Choisis ton niveau. Les langues de pratique seront proposées plus tard.': 'Choose your level to get started. Practice languages will be available soon.',
    'Langue de l’interface': 'Interface language',
    'Langue de pratique': 'Practice language',
    'Options à venir': 'Coming soon',
    'Ton niveau': 'Your level',
    'Un espace encourageant et sans jugement.': 'A supportive, judgment-free space.',
    'TON PARCOURS COMMENCE ICI': 'YOUR JOURNEY STARTS HERE',
    'Créer un compte': 'Create an account',
    'Content de te revoir': 'Welcome back',
    'Choisis ta langue d’interface ci-dessus.': 'Choose your interface language above.',
    'Mode démonstration : aucune authentification n’est reliée à un serveur. L’inscription Enseignant ouvre son espace. La connexion de démonstration ouvre l’espace Élève ; le rôle du compte sera déterminé après intégration de l’API.': 'Demo mode: sign-in is not connected to a server. Teacher registration opens the teacher dashboard. Demo sign-in opens the student area; account roles will come from the API when it is connected.',
    'Connexion': 'Log in', 'Inscription': 'Sign up', 'Nom complet': 'Full name', 'Ton nom': 'Your name',
    'Je suis :': 'I am a:', 'Élève': 'Student', 'Enseignant': 'Teacher', 'Adresse e-mail': 'Email address',
    'Mot de passe': 'Password', '8 caractères minimum': 'At least 8 characters',
    'J’accepte que mes données soient utilisées pour suivre ma\n                    progression.': 'I agree to the use of my data to track my progress.',
    'Créer mon compte': 'Create my account', 'Se connecter': 'Log in',
    'Veuillez remplir tous les champs obligatoires.': 'Please fill in all required fields.',
    'Veuillez saisir votre nom.': 'Please enter your name.', 'Le mot de passe doit contenir au moins 8 caractères.': 'Password must be at least 8 characters long.',
    'Veuillez confirmer votre consentement.': 'Please confirm your consent.',
    'ESPACE ÉLÈVE': 'STUDENT AREA', 'Rejoindre une classe': 'Join a class',
    'Entre le code fourni par ton enseignant pour accéder à ton espace d’apprentissage.': 'Enter the code from your teacher to access your learning space.',
    'Code de classe': 'Class code', 'Exemple : ABC123': 'Example: ABC123',
    'Mode démonstration : tout code non vide est accepté localement. Aucune classe n’est vérifiée sur un serveur.': 'Demo mode: any non-empty code is accepted on this device. No class is checked on a server.',
    'Veuillez saisir le code de votre classe.': 'Please enter your class code.', 'Rejoindre la classe': 'Join class',
    'Modifier mes préférences': 'Edit my preferences', 'ESPACE ENSEIGNANT': 'TEACHER DASHBOARD', 'Continuer': 'Continue',
    'Suivez l’activité de votre classe et accompagnez les élèves dans leur apprentissage.': 'Track your class activity and support your students as they learn.',
    'Élèves dans la classe': 'Students in class', 'Nombre d’élèves inscrits': 'Enrolled students',
    'Sessions réalisées': 'Sessions completed', 'Disponible après connexion au backend': 'Available when the backend is connected',
    'Erreurs fréquentes': 'Common errors', 'Disponible après analyse des récapitulatifs': 'Available after recap analysis',
    'Ma classe': 'My class', 'Créez une classe pour commencer le suivi des élèves.': 'Create a class to start tracking students.',
    'Activité récente': 'Recent activity', 'Les sessions récentes et les récapitulatifs des élèves seront affichés ici.': 'Recent sessions and student recaps will appear here.',
    'Les données d’activité seront disponibles après la connexion au backend.': 'Activity data will be available when the backend is connected.',
    'Gestion pédagogique': 'Teaching tools', 'Les outils de gestion seront activés au fur et à mesure de l’intégration des fonctionnalités.': 'Teaching tools will become available as features are connected.',
    'Scénarios': 'Scenarios', 'Gestion à connecter au backend.': 'Management will be connected to the backend.',
    'Devoirs': 'Assignments', 'Attribution à connecter au backend.': 'Assignment tools will be connected to the backend.',
    'Rapport PDF': 'PDF report', 'Export à connecter au backend.': 'Export will be connected to the backend.',
    'Mon profil': 'My profile', 'Consulter mes informations.': 'View my information.', 'ESPACE APPRENANT': 'LEARNER AREA',
    'Prêt à pratiquer aujourd’hui ?': 'Ready to practice today?', 'Niveau': 'Level', 'Commencer une session': 'Start a session',
    'Ton espace': 'Your space', 'Mes conversations': 'My conversations', 'Choisis un scénario et entraîne-toi.': 'Choose a scenario and practice.',
    'Mon récapitulatif': 'My recap', 'Retrouve ta dernière réponse et les conseils.': 'Review your last answer and tips.',
    'Consulte tes préférences.': 'View your preferences.', 'ENTRAÎNEMENT': 'PRACTICE', 'Choisis un scénario': 'Choose a scenario',
    'Sélectionne une situation pour commencer à parler.': 'Choose a situation to start speaking.', 'CONVERSATION GUIDÉE': 'GUIDED CONVERSATION',
    'Langue de pratique : à venir': 'Practice language: coming soon', 'Désactiver la lecture vocale': 'Turn off text-to-speech',
    'Activer la lecture vocale': 'Turn on text-to-speech', 'Réécouter': 'Listen again', 'Masquer les suggestions': 'Hide suggestions',
    'Aide-moi': 'Help me', 'Pourriez-vous parler plus lentement, s’il vous plaît ?': 'Could you speak more slowly, please?',
    'Pouvez-vous me donner un exemple ?': 'Could you give me an example?', 'J’aimerais en savoir plus.': 'I’d like to know more.',
    'Écris ta réponse...': 'Write your answer...', 'Envoyer': 'Send', 'Terminer la session': 'Finish session',
    'RÉCAPITULATIF': 'SESSION RECAP', 'Bravo, tu as participé !': 'Great work taking part!',
    'Tu as pratiqué une courte conversation. Bravo pour ta participation !': 'You practiced a short conversation. Great job taking part!',
    'Chaque conversation t’aide à prendre confiance.': 'Every conversation helps you build confidence.',
    'Tes points forts': 'Your strengths', '• Tu as participé et tu as essayé de répondre.': '• You took part and tried to answer.',
    'Erreurs de grammaire': 'Grammar errors', 'L’analyse sera disponible après la connexion au service de correction.': 'Analysis will be available when the correction service is connected.',
    'Erreurs de vocabulaire': 'Vocabulary errors', 'Pour continuer': 'Keep going', '• Refais le même scénario pour te sentir plus à l’aise.': '• Try the same scenario again to feel more comfortable.',
    'Refaire une session': 'Try another session', 'Retour à l’accueil': 'Back to home', 'MON PROFIL': 'MY PROFILE',
    'Modifier mes préférences': 'Edit my preferences', 'Se déconnecter': 'Log out', 'Ouvrir le profil': 'Open profile',
    'Fonction en préparation': 'Coming soon', 'La lecture vocale': 'Text-to-speech', 'La relecture audio': 'Audio replay', 'La saisie vocale': 'Voice input',
    ' sera disponible après l’intégration de la synthèse et de la reconnaissance vocales.': ' will be available when speech playback and recognition are connected.',
    'La création et le partage des classes seront disponibles après la connexion au backend.': 'Class creation and sharing will be available when the backend is connected.',
    'Créer une classe': 'Create a class', 'Bonjour, ': 'Hello, ',
    '• Refais le même scénario pour te sentir plus à l’aise.': '• Try the same scenario again to feel more comfortable.',
    'Scénarios': 'Scenarios', 'Vie quotidienne': 'Everyday life', 'Parler de ta journée et de tes habitudes.': 'Talk about your day and routines.',
    'Salut ! Comment s’est passée ta journée ?': 'Hi! How was your day?', 'Voyage': 'Travel', 'Préparer un voyage et demander son chemin.': 'Plan a trip and ask for directions.',
    'Bonjour ! Où aimerais-tu voyager et pourquoi ?': 'Hello! Where would you like to travel, and why?', 'Études': 'Studies',
    'Parler de tes études et de tes projets.': 'Talk about your studies and plans.', 'Qu’est-ce que tu étudies en ce moment ?': 'What are you studying at the moment?',
    'Travail': 'Work', 'S’entraîner aux conversations professionnelles.': 'Practice workplace conversations.',
    'Bonjour ! Peux-tu te présenter en quelques phrases ?': 'Hello! Can you introduce yourself in a few sentences?',
    'Bonjour ! On va pratiquer ensemble. Réponds avec quelques phrases.': 'Hello! Let’s practice together. Answer in a few sentences.',
    'Merci pour ta réponse ! Continue à développer ton idée avec une ou deux phrases supplémentaires.': 'Thanks for your answer! Keep developing your idea with one or two more sentences.',
    'Niveau ': 'Level ', ' · Langue de pratique : à venir': ' · Practice language: coming soon', 'Ta réponse : ': 'Your answer: ',
    'Créer une classe': 'Create a class', 'Fonction en préparation': 'Coming soon',
    ' sera disponible après l’intégration de la synthèse et de la reconnaissance vocales.': ' will be available when speech playback and recognition are connected.',
    'La lecture vocale': 'Text-to-speech', 'La relecture audio': 'Audio replay', 'La saisie vocale': 'Voice input',
    'La création et le partage des classes seront disponibles après la connexion au backend.': 'Class creation and sharing will be available when the backend is connected.',
    'Utiliser le microphone (fonction en préparation)': 'Use the microphone (coming soon)',
  },
  ar: {
    'Ta session a expiré. Connecte-toi à nouveau.': 'انتهت جلستك. يرجى تسجيل الدخول مجددًا.',
    'Chargement…': 'جارٍ التحميل…', 'Nom du groupe': 'اسم القسم', 'Code :': 'الرمز:', 'Mot à traduire': 'كلمة للترجمة', 'Traduire': 'ترجم',
    'Apprendre en confiance': 'تعلّم بثقة', 'PERSONNALISATION': 'تخصيص التعلّم',
    'Prépare ton apprentissage.': 'استعد للتعلّم.',
    'Choisis ton niveau. Les langues de pratique seront proposées plus tard.': 'اختر مستواك للبدء. ستتوفر لغات الممارسة قريبًا.',
    'Langue de l’interface': 'لغة الواجهة', 'Langue de pratique': 'لغة الممارسة', 'Options à venir': 'ستتوفر قريبًا',
    'Ton niveau': 'مستواك', 'Un espace encourageant et sans jugement.': 'مساحة مشجعة وخالية من الأحكام.',
    'TON PARCOURS COMMENCE ICI': 'تبدأ رحلتك من هنا', 'Créer un compte': 'إنشاء حساب', 'Content de te revoir': 'مرحبًا بعودتك',
    'Choisis ta langue d’interface ci-dessus.': 'اختر لغة الواجهة من الأعلى.',
    'Mode démonstration : aucune authentification n’est reliée à un serveur. L’inscription Enseignant ouvre son espace. La connexion de démonstration ouvre l’espace Élève ; le rôle du compte sera déterminé après intégration de l’API.': 'وضع تجريبي: تسجيل الدخول غير متصل بخادم. يفتح تسجيل المعلّم لوحة المعلّم مباشرة. يفتح الدخول التجريبي مساحة الطالب؛ وسيُحدَّد دور الحساب بعد ربط واجهة البرمجة.',
    'Connexion': 'تسجيل الدخول', 'Inscription': 'إنشاء حساب', 'Nom complet': 'الاسم الكامل', 'Ton nom': 'اسمك',
    'Je suis :': 'أنا:', 'Élève': 'طالب', 'Enseignant': 'معلّم', 'Adresse e-mail': 'البريد الإلكتروني', 'Mot de passe': 'كلمة المرور',
    '8 caractères minimum': '8 أحرف على الأقل', 'J’accepte que mes données soient utilisées pour suivre ma\n                    progression.': 'أوافق على استخدام بياناتي لمتابعة تقدّمي.',
    'Créer mon compte': 'إنشاء حسابي', 'Se connecter': 'دخول', 'Veuillez remplir tous les champs obligatoires.': 'يرجى ملء جميع الحقول المطلوبة.',
    'Veuillez saisir votre nom.': 'يرجى إدخال اسمك.', 'Le mot de passe doit contenir au moins 8 caractères.': 'يجب ألا تقل كلمة المرور عن 8 أحرف.',
    'Veuillez confirmer votre consentement.': 'يرجى تأكيد موافقتك.', 'ESPACE ÉLÈVE': 'مساحة الطالب', 'Rejoindre une classe': 'الانضمام إلى صف',
    'Entre le code fourni par ton enseignant pour accéder à ton espace d’apprentissage.': 'أدخل الرمز الذي قدّمه معلّمك للوصول إلى مساحة التعلّم.',
    'Code de classe': 'رمز الصف', 'Exemple : ABC123': 'مثال: ABC123',
    'Mode démonstration : tout code non vide est accepté localement. Aucune classe n’est vérifiée sur un serveur.': 'وضع تجريبي: يُقبل أي رمز غير فارغ على هذا الجهاز. لا يتم التحقق من الصف عبر خادم.',
    'Veuillez saisir le code de votre classe.': 'يرجى إدخال رمز الصف.', 'Rejoindre la classe': 'انضم إلى الصف', 'Modifier mes préférences': 'تعديل تفضيلاتي', 'Continuer': 'متابعة',
    'ESPACE ENSEIGNANT': 'لوحة المعلّم', 'Suivez l’activité de votre classe et accompagnez les élèves dans leur apprentissage.': 'تابع نشاط صفك وساعد الطلاب في رحلتهم التعليمية.',
    'Élèves dans la classe': 'الطلاب في الصف', 'Nombre d’élèves inscrits': 'عدد الطلاب المسجلين', 'Sessions réalisées': 'الجلسات المكتملة',
    'Disponible après connexion au backend': 'سيتوفر بعد ربط الخادم', 'Erreurs fréquentes': 'الأخطاء الشائعة',
    'Disponible après analyse des récapitulatifs': 'سيتوفر بعد تحليل الملخصات', 'Ma classe': 'صفي', 'Créez une classe pour commencer le suivi des élèves.': 'أنشئ صفًا لبدء متابعة الطلاب.',
    'Activité récente': 'النشاط الأخير', 'Les sessions récentes et les récapitulatifs des élèves seront affichés ici.': 'ستظهر الجلسات الأخيرة وملخصات الطلاب هنا.',
    'Les données d’activité seront disponibles après la connexion au backend.': 'ستتوفر بيانات النشاط بعد ربط الخادم.', 'Gestion pédagogique': 'أدوات التعليم',
    'Les outils de gestion seront activés au fur et à mesure de l’intégration des fonctionnalités.': 'ستتوفر أدوات التعليم مع إضافة الميزات.',
    'Scénarios': 'السيناريوهات', 'Gestion à connecter au backend.': 'ستُربط الإدارة بالخادم.', 'Devoirs': 'الواجبات',
    'Attribution à connecter au backend.': 'سيُربط إسناد الواجبات بالخادم.', 'Rapport PDF': 'تقرير PDF', 'Export à connecter au backend.': 'سيُربط التصدير بالخادم.',
    'Mon profil': 'ملفي الشخصي', 'Consulter mes informations.': 'عرض معلوماتي.', 'ESPACE APPRENANT': 'مساحة المتعلّم',
    'Prêt à pratiquer aujourd’hui ?': 'هل أنت مستعد للممارسة اليوم؟', 'Niveau': 'المستوى', 'Commencer une session': 'ابدأ جلسة',
    'Ton espace': 'مساحتك', 'Mes conversations': 'محادثاتي', 'Choisis un scénario et entraîne-toi.': 'اختر سيناريو وتدرّب.',
    'Mon récapitulatif': 'ملخصي', 'Retrouve ta dernière réponse et les conseils.': 'راجع إجابتك الأخيرة والنصائح.', 'Consulte tes préférences.': 'راجع تفضيلاتك.',
    'ENTRAÎNEMENT': 'تدريب', 'Choisis un scénario': 'اختر سيناريو', 'Sélectionne une situation pour commencer à parler.': 'اختر موقفًا لبدء التحدث.',
    'CONVERSATION GUIDÉE': 'محادثة موجّهة', 'Langue de pratique : à venir': 'لغة الممارسة: ستتوفر قريبًا',
    'Désactiver la lecture vocale': 'إيقاف القراءة الصوتية', 'Activer la lecture vocale': 'تشغيل القراءة الصوتية', 'Réécouter': 'استمع مجددًا',
    'Masquer les suggestions': 'إخفاء الاقتراحات', 'Aide-moi': 'ساعدني', 'Pourriez-vous parler plus lentement, s’il vous plaît ?': 'هل يمكنك التحدث ببطء أكثر من فضلك؟',
    'Pouvez-vous me donner un exemple ?': 'هل يمكنك إعطائي مثالًا؟', 'J’aimerais en savoir plus.': 'أود معرفة المزيد.', 'Écris ta réponse...': 'اكتب إجابتك...',
    'Envoyer': 'إرسال', 'Terminer la session': 'إنهاء الجلسة', 'RÉCAPITULATIF': 'ملخص الجلسة', 'Bravo, tu as participé !': 'أحسنت، لقد شاركت!',
    'Tu as pratiqué une courte conversation. Bravo pour ta participation !': 'تدرّبت على محادثة قصيرة. أحسنت المشاركة!',
    'Chaque conversation t’aide à prendre confiance.': 'كل محادثة تساعدك على اكتساب الثقة.', 'Tes points forts': 'نقاط قوتك',
    '• Tu as participé et tu as essayé de répondre.': '• شاركت وحاولت الإجابة.', 'Erreurs de grammaire': 'أخطاء القواعد',
    'L’analyse sera disponible après la connexion au service de correction.': 'سيتوفر التحليل بعد ربط خدمة التصحيح.', 'Erreurs de vocabulaire': 'أخطاء المفردات',
    'Pour continuer': 'للمتابعة', '• Refais le même scénario pour te sentir plus à l’aise.': '• أعد السيناريو نفسه لتشعر براحة أكبر.',
    'Refaire une session': 'أعد الجلسة', 'Retour à l’accueil': 'العودة إلى الرئيسية', 'MON PROFIL': 'ملفي الشخصي',
    'Modifier mes préférences': 'تعديل تفضيلاتي', 'Se déconnecter': 'تسجيل الخروج', 'Ouvrir le profil': 'فتح الملف الشخصي',
    'Fonction en préparation': 'قريبًا', 'Créer une classe': 'إنشاء صف', 'Bonjour, ': 'مرحبًا، ',
    'Vie quotidienne': 'الحياة اليومية', 'Parler de ta journée et de tes habitudes.': 'تحدث عن يومك وعاداتك.', 'Salut ! Comment s’est passée ta journée ?': 'مرحبًا! كيف كان يومك؟',
    'Voyage': 'السفر', 'Préparer un voyage et demander son chemin.': 'خطط لرحلة واسأل عن الاتجاهات.', 'Bonjour ! Où aimerais-tu voyager et pourquoi ?': 'مرحبًا! إلى أين تود السفر ولماذا؟',
    'Études': 'الدراسة', 'Parler de tes études et de tes projets.': 'تحدث عن دراستك وخططك.', 'Qu’est-ce que tu étudies en ce moment ?': 'ماذا تدرس حاليًا؟',
    'Travail': 'العمل', 'S’entraîner aux conversations professionnelles.': 'تدرّب على محادثات العمل.', 'Bonjour ! Peux-tu te présenter en quelques phrases ?': 'مرحبًا! هل يمكنك تقديم نفسك في بضع جمل؟',
    'Bonjour ! On va pratiquer ensemble. Réponds avec quelques phrases.': 'مرحبًا! لنتدرّب معًا. أجب ببضع جمل.',
    'Merci pour ta réponse ! Continue à développer ton idée avec une ou deux phrases supplémentaires.': 'شكرًا على إجابتك! واصل شرح فكرتك بجملة أو جملتين إضافيتين.',
    'Niveau ': 'المستوى ', ' · Langue de pratique : à venir': ' · لغة الممارسة: ستتوفر قريبًا', 'Ta réponse : ': 'إجابتك: ',
    ' sera disponible après l’intégration de la synthèse et de la reconnaissance vocales.': ' ستتوفر بعد ربط تشغيل الصوت والتعرّف عليه.',
    'La lecture vocale': 'القراءة الصوتية', 'La relecture audio': 'إعادة الاستماع', 'La saisie vocale': 'الإدخال الصوتي',
    'La création et le partage des classes seront disponibles après la connexion au backend.': 'سيتوفر إنشاء الصفوف ومشاركتها بعد ربط الخادم.',
    'Utiliser le microphone (fonction en préparation)': 'استخدام الميكروفون (قريبًا)',
  },
}

function translate(locale, value) {
  if (typeof value !== 'string' || locale === 'fr') return value
  const dictionary = TRANSLATIONS[locale]
  if (!dictionary) return value
  if (dictionary[value] !== undefined) return dictionary[value]
  const normalized = value.replace(/\s+/g, ' ').trim()
  const normalizedKey = Object.keys(dictionary).find(
    (key) => key.replace(/\s+/g, ' ').trim() === normalized,
  )
  return normalizedKey ? dictionary[normalizedKey] : value
}

function translateChildren(children, locale) {
  if (typeof children === 'string') return translate(locale, children)
  if (Array.isArray(children)) return children.map((child) => translateChildren(child, locale))
  return children
}

function Text({ children, style, ...props }) {
  const locale = useContext(LocaleContext)
  const flattenedStyle = StyleSheet.flatten(style)
  return (
    <NativeText
      {...props}
      style={[
        style,
        locale === 'ar' && {
          writingDirection: 'rtl',
          textAlign: flattenedStyle?.textAlign === 'center' ? 'center' : 'right',
        },
      ]}
    >
      {translateChildren(children, locale)}
    </NativeText>
  )
}

const INITIAL_MESSAGES = [
  {
    id: 1,
    sender: 'assistant',
    text: 'Bonjour ! On va pratiquer ensemble. Réponds avec quelques phrases.',
  },
]

export default function App() {
  const [screen, setScreen] = useState('auth')
  const [locale, setLocale] = useState('fr')
  const [authMode, setAuthMode] = useState('login')
  const [role, setRole] = useState('student')
  const [classCode, setClassCode] = useState('')
  const [hasJoinedClass, setHasJoinedClass] = useState(false)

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
  const [helpSuggestionsVisible, setHelpSuggestionsVisible] = useState(false)
  const [helpSuggestions, setHelpSuggestions] = useState([])
  const [translationWord, setTranslationWord] = useState('')
  const [translatedWord, setTranslatedWord] = useState('')
  const [studentAssignments, setStudentAssignments] = useState([])
  const [practiceLanguage, setPracticeLanguage] = useState('fr')
  const [sessionsHistory, setSessionsHistory] = useState([])
  const [selectedHistory, setSelectedHistory] = useState(null)
  const [voiceEnabled, setVoiceEnabled] = useState(false)
  const [busy, setBusy] = useState(false)
  const [classInfo, setClassInfo] = useState(null)
  const [sessionId, setSessionId] = useState(null)
  const [scenarios, setScenarios] = useState([])
  const [recap, setRecap] = useState(null)
  const [teacherStats, setTeacherStats] = useState(null)
  const [teacherClassName, setTeacherClassName] = useState('')

  useEffect(() => {
    expireMobileSession = () => {
      setUser(null); setClassInfo(null); setHasJoinedClass(false); setScreen('auth')
      setFeedback(translate(locale, 'Ta session a expiré. Connecte-toi à nouveau.'))
    }
    return () => { expireMobileSession = () => {} }
  }, [locale])

  async function createTeacherClass() {
    setBusy(true); setFeedback('')
    try {
      const created = await api.createClass({ name: teacherClassName.trim() })
      setClassInfo(created); setTeacherClassName('')
      const stats = await api.getDashboard(created.id); setTeacherStats(stats)
    } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  async function loadScenarios(language = practiceLanguage) {
    setBusy(true); setFeedback('')
    try {
      const items = await api.listScenarios({ language, class_id: classInfo?.id })
      setScenarios(items); showScreen('scenarios')
    } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  async function openHistory() {
    setBusy(true); setFeedback(''); setSelectedHistory(null)
    try { setSessionsHistory(await api.getMySessions()); showScreen('history') }
    catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  async function openLatestRecap() {
    setBusy(true); setFeedback('')
    try {
      const history = await api.getMySessions()
      setSessionsHistory(history)
      setRecap(history.find((item) => item.recap)?.recap || null)
      showScreen('recap')
    } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  async function openAssignment(assignment) {
    setBusy(true); setFeedback('')
    try {
      const items = await api.listScenarios({ class_id: assignment.class_id })
      const chosen = items.find((item) => item.id === assignment.scenario_id)
      if (!chosen) throw new Error('Scenario for this assignment was not found.')
      await openScenario(chosen, assignment)
    } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  const isRegister = authMode === 'register'
  const isRTL = locale === 'ar'

  function showScreen(nextScreen) {
    setFeedback('')
    setScreen(nextScreen)
  }

  async function handleAuth() {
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

    if (isRegister && role === 'student' && !consent) {
      setFeedback('Veuillez confirmer votre consentement.')
      return
    }

    setBusy(true)
    try {
      const result = isRegister
        ? await api.register({ name: name.trim(), email: email.trim(), password, role, consent_confirmed: role === 'student' ? consent : true })
        : await api.login({ email: email.trim(), password })
      accessToken = result.access_token
      setUser(result.user)
      setClassCode(''); setHasJoinedClass(false)
      const classes = await api.listClasses()
      if (result.user.role === 'teacher') {
        if (classes.length) { setClassInfo(classes[0]); const stats = await api.getDashboard(classes[0].id); setTeacherStats(stats) }
        showScreen('teacher')
      } else if (classes.length) {
        setClassInfo(classes[0]); setStudentAssignments(await api.getMyAssignments()); setHasJoinedClass(true); showScreen('home')
      } else showScreen('class-code')
    } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  function handleLogout() {
    accessToken = null
    setUser(null)
    setSelectedScenario(null)
    setMessages(INITIAL_MESSAGES)
    setDraft('')
    setAuthMode('login')
    setRole('student')
    setConsent(false)
    setClassCode('')
    setHasJoinedClass(false)
    setHelpSuggestionsVisible(false)
    setVoiceEnabled(false)
    showScreen('auth')
  }

  function getHomeScreen() {
    if (user?.role === 'teacher') return 'teacher'
    return hasJoinedClass ? 'home' : 'class-code'
  }

  async function openClass() {
    if (!classCode.trim()) {
      setFeedback('Veuillez saisir le code de votre classe.')
      return
    }

    setBusy(true)
    try {
      const joined = await api.joinClass({ join_code: classCode.trim().toUpperCase() })
      setClassInfo(joined); setStudentAssignments(await api.getMyAssignments()); setFeedback(''); setHasJoinedClass(true); showScreen('home')
    } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  async function openScenario(scenario, assignment = null) {
    setBusy(true)
    try {
      const session = await api.startSession({ scenario_id: scenario.id, level, assignment_id: assignment?.id || null })
      setSessionId(session.session_id)
    setSelectedScenario(scenario)
    setMessages([
      {
        id: 1,
        sender: 'assistant',
        text: session.opening_message,
      },
    ])
    setDraft('')
    setHelpSuggestionsVisible(false)
    setVoiceEnabled(false)
    showScreen('conversation')
    } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  async function sendMessage() {
    const text = draft.trim()

    if (!text) return

    const userMessage = {
      id: Date.now(),
      sender: 'user',
      text,
    }

    setBusy(true); setFeedback('')
    try {
      const result = await api.sendMessage(sessionId, text)
      setMessages((current) => [...current, userMessage, { id: Date.now() + 1, sender: 'assistant', text: result.reply }])
      setLastAnswer(text); setDraft('')
    } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  async function askForHelp() {
    setFeedback('')
    if (helpSuggestionsVisible) { setHelpSuggestionsVisible(false); return }
    setBusy(true)
    try { const result = await api.getHelp(sessionId); setHelpSuggestions(result.suggestions); setHelpSuggestionsVisible(true) }
    catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  async function translateWord() {
    if (!translationWord.trim()) return
    setBusy(true); setFeedback('')
    try { const result = await api.translate(sessionId, translationWord.trim(), selectedScenario?.language === 'fr' ? 'en' : 'fr'); setTranslatedWord(result.translation) }
    catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  function addSuggestionToDraft(suggestion) {
    setDraft((current) => (current ? `${current} ${suggestion}` : suggestion))
  }

  function showVoicePlaceholder(action) {
    Alert.alert(
      translate(locale, 'Fonction en préparation'),
      `${translate(locale, action)}${translate(locale, ' sera disponible après l’intégration de la synthèse et de la reconnaissance vocales.')}`,
    )
  }

  function repeatSession() {
    if (selectedScenario) {
      openScenario(selectedScenario)
      return
    }
    showScreen('scenarios')
  }

  async function finishSession() {
    setBusy(true)
    try { setRecap(await api.endSession(sessionId)); showScreen('recap') }
    catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') }
    finally { setBusy(false) }
  }

  return (
    <LocaleContext.Provider value={locale}>
      <KeyboardAvoidingView
        style={[styles.app, isRTL && styles.rtl]}
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
      <StatusBar barStyle="dark-content" backgroundColor={COLORS.background} />

      <View style={styles.topBar}>
        <Pressable onPress={() => showScreen(user ? getHomeScreen() : 'auth')}>
          <Text style={styles.brand}>Parlo</Text>
        </Pressable>

        {user && (user.role === 'teacher' || hasJoinedClass) ? (
          <Pressable
            accessibilityLabel={translate(locale, 'Ouvrir le profil')}
            onPress={() => showScreen('profile')}
            style={styles.profileButton}
          >
            <Text style={styles.profileButtonText}>
              {user.name?.charAt(0)?.toUpperCase() || 'P'}
            </Text>
          </Pressable>
        ) : (
          <Text style={styles.topBarCaption}>{locale === 'fr' ? 'Apprendre en confiance' : translate(locale, 'Apprendre en confiance')}</Text>
        )}
      </View>

      <ScrollView
        contentContainerStyle={styles.scrollContent}
        keyboardShouldPersistTaps="handled"
      >
        <View style={styles.container}>
          {screen === 'preferences' && user?.role === 'student' && (
            <>
              <View style={styles.hero}>
                <Text style={styles.eyebrow}>PERSONNALISATION</Text>
                <Text style={styles.heroTitle}>Prépare ton apprentissage.</Text>
                <Text style={styles.heroDescription}>Choisis ton niveau. Les langues de pratique seront proposées plus tard.</Text>
              </View>

              <View style={styles.card}>
                <Text style={[styles.fieldLabel, styles.sectionSpacing]}>
                  Langue de pratique
                </Text>
                <View style={styles.disabledOption} accessibilityState={{ disabled: true }}>
                  <Text style={styles.disabledOptionText}>Options à venir</Text>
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
                    showScreen(user.role === 'teacher' ? 'teacher' : 'class-code')
                  }}
                />
                <SecondaryButton
                  label="Se déconnecter"
                  onPress={handleLogout}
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
              <Text style={styles.bodyText}>Choisis ta langue d’interface ci-dessus.</Text>
              <Text style={styles.fieldLabel}>{locale === 'fr' ? 'Langue de l’interface' : translate(locale, 'Langue de l’interface')}</Text>
              <View style={[styles.languageRow, isRTL && styles.rtlRow]}>
                {[
                  { id: 'fr', label: 'Français' },
                  { id: 'ar', label: 'العربية' },
                  { id: 'en', label: 'English' },
                ].map((item) => (
                  <Pressable
                    key={item.id}
                    accessibilityRole="button"
                    accessibilityState={{ selected: locale === item.id }}
                    onPress={() => setLocale(item.id)}
                    style={[styles.languageButton, locale === item.id && styles.languageButtonSelected]}
                  >
                    <NativeText style={[styles.languageButtonText, locale === item.id && styles.languageButtonTextSelected]}>{item.label}</NativeText>
                  </Pressable>
                ))}
              </View>
              <Text style={styles.demoNotice}>
                Mode démonstration : aucune authentification n’est reliée à un serveur. L’inscription Enseignant ouvre son espace. La connexion de démonstration ouvre l’espace Élève ; le rôle du compte sera déterminé après intégration de l’API.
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

              {isRegister && (
                <>
                  <Text style={styles.fieldLabel}>Je suis :</Text>
                  <View style={styles.optionRow}>
                    <ChoiceButton
                      label="Élève"
                      selected={role === 'student'}
                      onPress={() => {
                        setRole('student')
                        setConsent(false)
                      }}
                    />
                    <ChoiceButton
                      label="Enseignant"
                      selected={role === 'teacher'}
                      onPress={() => {
                        setRole('teacher')
                        setConsent(false)
                      }}
                    />
                  </View>
                </>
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

              {isRegister && role === 'student' && (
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

            </View>
          )}

          {screen === 'class-code' && user?.role === 'student' && (
            <View style={styles.card}>
              <Text style={styles.eyebrow}>ESPACE ÉLÈVE</Text>
              <Text style={styles.pageTitle}>Rejoindre une classe</Text>
              <Text style={styles.bodyText}>
                Entre le code fourni par ton enseignant pour accéder à ton espace d’apprentissage.
              </Text>
              <Field
                label="Code de classe"
                value={classCode}
                onChangeText={setClassCode}
                placeholder="Exemple : ABC123"
                autoCapitalize="characters"
                autoCorrect={false}
              />
              {feedback !== '' && <Feedback text={feedback} />}
              <PrimaryButton label={busy ? 'Chargement…' : 'Rejoindre la classe'} onPress={openClass} />
              <SecondaryButton
                label="Modifier mes préférences"
                onPress={() => showScreen('preferences')}
              />
            </View>
          )}

          {screen === 'teacher' && user?.role === 'teacher' && (
            <>
              <View style={styles.welcomeBlock}>
                <Text style={styles.eyebrow}>ESPACE ENSEIGNANT</Text>
                <Text style={styles.pageTitle}>Bonjour, {user.name} !</Text>
                <Text style={styles.bodyText}>
                  Suivez l’activité de votre classe et accompagnez les élèves dans leur apprentissage.
                </Text>
              </View>
              <View style={styles.metricGrid}>
                <View style={styles.metricCard}>
                  <Text style={styles.infoLabel}>Élèves dans la classe</Text>
                  <Text style={styles.metricValue}>{teacherStats?.students_count ?? 0}</Text>
                  <Text style={styles.metricCaption}>Nombre d’élèves inscrits</Text>
                </View>
                <View style={styles.metricCard}>
                  <Text style={styles.infoLabel}>Sessions réalisées</Text>
                  <Text style={styles.metricValue}>{teacherStats?.sessions_count ?? '—'}</Text>
                  <Text style={styles.metricCaption}>Disponible après connexion au backend</Text>
                </View>
                <View style={styles.metricCard}>
                  <Text style={styles.infoLabel}>Erreurs fréquentes</Text>
                  <Text style={styles.metricValue}>{teacherStats?.top_errors?.length ?? '—'}</Text>
                  <Text style={styles.metricCaption}>Disponible après analyse des récapitulatifs</Text>
                </View>
              </View>

              <View style={styles.dashboardGrid}>
                <View style={styles.dashboardPanel}>
                  <Text style={styles.sectionTitle}>Ma classe</Text>
                  {classInfo ? <><Text style={styles.infoValue}>{classInfo.name}</Text><Text style={styles.bodyText}>Code : {classInfo.join_code || '—'}</Text></> : <><Field label="Nom du groupe" value={teacherClassName} onChangeText={setTeacherClassName} placeholder="Français 2A" /><PrimaryButton label={busy ? 'Chargement…' : 'Créer une classe'} onPress={createTeacherClass} /></>}
                  {feedback !== '' && <Feedback text={feedback} />}
                </View>
                <View style={styles.dashboardPanel}>
                  <Text style={styles.sectionTitle}>Activité récente</Text>
                  <Text style={styles.bodyText}>
                    Les sessions récentes et les récapitulatifs des élèves seront affichés ici.
                  </Text>
                  <Text style={styles.placeholderText}>
                    Les données d’activité seront disponibles après la connexion au backend.
                  </Text>
                </View>
              </View>

              <View style={styles.dashboardPanel}>
                <Text style={styles.sectionTitle}>Gestion pédagogique</Text>
                <Text style={styles.bodyText}>
                  Les outils de gestion seront activés au fur et à mesure de l’intégration des fonctionnalités.
                </Text>
                <View style={styles.placeholderGrid}>
                  <View style={styles.placeholderTile}>
                    <Text style={styles.menuTitle}>Scénarios</Text>
                    <Text style={styles.metricCaption}>Gestion à connecter au backend.</Text>
                  </View>
                  <View style={styles.placeholderTile}>
                    <Text style={styles.menuTitle}>Devoirs</Text>
                    <Text style={styles.metricCaption}>Attribution à connecter au backend.</Text>
                  </View>
                  <View style={styles.placeholderTile}>
                    <Text style={styles.menuTitle}>Rapport PDF</Text>
                    <Text style={styles.metricCaption}>Export à connecter au backend.</Text>
                  </View>
                </View>
              </View>
              <MenuCard
                title="Mon profil"
                description="Consulter mes informations."
                onPress={() => showScreen('profile')}
              />
            </>
          )}

          {screen === 'home' && user?.role === 'student' && (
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
                <Text style={styles.infoLabel}>Langue de pratique</Text>
                <Text style={styles.infoValue}>Options à venir</Text>
                <Text style={styles.infoLabel}>Ton niveau</Text>
                <Text style={styles.infoValue}>{level}</Text>
              </View>

              <PrimaryButton
                label="Commencer une session"
                onPress={loadScenarios}
              />
              {studentAssignments.map((assignment) => <MenuCard key={assignment.id} title={`Devoir · ${assignment.status}`} description={`Échéance : ${new Date(assignment.due_date).toLocaleDateString()}`} onPress={() => openAssignment(assignment)} />)}

              <Text style={[styles.sectionTitle, styles.sectionSpacing]}>
                Ton espace
              </Text>

              <MenuCard title="Mes conversations" description="Choisis un scénario et entraîne-toi." onPress={openHistory} />
              <MenuCard
                title="Mon récapitulatif"
                description="Retrouve ta dernière réponse et les conseils."
                onPress={openLatestRecap}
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

              <View style={styles.languageRow}>
                {['fr', 'en'].map((language) => <ChoiceButton key={language} label={language === 'fr' ? 'Français' : 'English'} selected={practiceLanguage === language} onPress={() => { setPracticeLanguage(language); loadScenarios(language) }} />)}
              </View>

              {scenarios.map((scenario) => (
                <MenuCard
                  key={scenario.id}
                  title={scenario.title}
                  description={scenario.description}
                  onPress={() => openScenario(scenario)}
                />
              ))}
              {feedback !== '' && <Feedback text={feedback} />}

              <SecondaryButton
                label="Retour à l’accueil"
                onPress={() => showScreen(getHomeScreen())}
              />
            </>
          )}

          {screen === 'history' && (
            <View style={styles.card}>
              <Text style={styles.eyebrow}>HISTORIQUE</Text>
              <Text style={styles.pageTitle}>Mes conversations</Text>
              {sessionsHistory.map((item) => <MenuCard key={item.session_id} title={`${item.scenario?.title || 'Conversation'} · ${item.level}`} description={`${new Date(item.created_at).toLocaleString()} · ${item.status}`} onPress={async () => { try { setSelectedHistory(await api.getSession(item.session_id)) } catch (error) { setFeedback(error.message || 'Une erreur est survenue. Réessaie.') } }} />)}
              {selectedHistory && <View style={styles.chatBox}>{(selectedHistory.history || []).map((message, index) => <Text key={`${message.role}-${index}`} style={styles.bodyText}>{message.role}: {message.text}</Text>)}</View>}
              {feedback !== '' && <Feedback text={feedback} />}
              <SecondaryButton label="Retour à l’accueil" onPress={() => showScreen(getHomeScreen())} />
            </View>
          )}

          {screen === 'conversation' && selectedScenario && (
            <>
              <Text style={styles.eyebrow}>CONVERSATION GUIDÉE</Text>
              <Text style={styles.pageTitle}>{selectedScenario.title}</Text>
                <Text style={styles.bodyText}>Niveau {level} · {selectedScenario.language}</Text>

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

              <View style={styles.conversationTools}>
                <SecondaryButton
                  label={
                    voiceEnabled
                      ? 'Désactiver la lecture vocale'
                      : 'Activer la lecture vocale'
                  }
                  onPress={() => {
                    setVoiceEnabled((enabled) => !enabled)
                    showVoicePlaceholder('La lecture vocale')
                  }}
                />
                <SecondaryButton
                  label="Réécouter"
                  onPress={() => showVoicePlaceholder('La relecture audio')}
                />
              </View>

              <SecondaryButton
                label={helpSuggestionsVisible ? 'Masquer les suggestions' : 'Aide-moi'}
                onPress={askForHelp}
              />

              {helpSuggestionsVisible && (
                <View style={styles.suggestionGrid}>
                  {helpSuggestions.map((suggestion) => (
                    <Pressable
                      key={suggestion}
                      onPress={() => addSuggestionToDraft(suggestion)}
                      style={styles.suggestionCard}
                    >
                      <Text style={styles.menuDescription}>{suggestion}</Text>
                    </Pressable>
                  ))}
                </View>
              )}

              <View style={styles.inputRow}>
                <TextInput value={translationWord} onChangeText={setTranslationWord} placeholder="Mot à traduire" style={[styles.chatInput, isRTL && styles.rtlInput]} />
                <Pressable onPress={translateWord} style={styles.sendButton}><Text style={styles.sendButtonText}>Traduire</Text></Pressable>
              </View>
              {translatedWord !== '' && <Text style={styles.bodyText}>{translatedWord}</Text>}

              <View style={styles.inputRow}>
                <TextInput
                  value={draft}
                  onChangeText={setDraft}
                  placeholder={translate(locale, 'Écris ta réponse...')}
                  style={[styles.chatInput, isRTL && styles.rtlInput]}
                  multiline
                />
                <Pressable
                  onPress={() => showVoicePlaceholder('La saisie vocale')}
                  style={styles.micButton}
                  accessibilityLabel={translate(locale, 'Utiliser le microphone (fonction en préparation)')}
                >
                  <Text style={styles.micButtonText}>🎙</Text>
                </Pressable>
                <Pressable onPress={sendMessage} style={styles.sendButton}>
                  <Text style={styles.sendButtonText}>Envoyer</Text>
                </Pressable>
              </View>

              {feedback !== '' && <Feedback text={feedback} />}
              <PrimaryButton label={busy ? 'Chargement…' : 'Terminer la session'} onPress={finishSession} />
            </>
          )}

          {screen === 'recap' && (
            <View style={styles.card}>
              <Text style={styles.eyebrow}>RÉCAPITULATIF</Text>
              <Text style={styles.pageTitle}>Bravo, tu as participé !</Text>
              <Text style={styles.bodyText}>{recap?.summary || 'Tu as pratiqué une courte conversation. Bravo pour ta participation !'}</Text>

              <Text style={styles.placeholderText}>{recap?.encouragement || 'Chaque conversation t’aide à prendre confiance.'}</Text>

              <View style={styles.recapPanel}>
                <Text style={styles.sectionTitle}>Tes points forts</Text>
                {(recap?.strengths || ['Tu as participé et tu as essayé de répondre.']).map((item, index) => <Text key={`strength-${index}`} style={styles.recapAnswer}>• {item}</Text>)}

                <Text style={[styles.sectionTitle, styles.recapSpacing]}>
                  Erreurs de grammaire
                </Text>
                {(recap?.errors || []).filter((item) => item.type === 'grammar').map((item, index) => <Text key={`grammar-${index}`} style={styles.recapAnswer}>{item.original} → {item.correction} · {item.explanation}</Text>)}

                <Text style={[styles.sectionTitle, styles.recapSpacing]}>
                  Erreurs de vocabulaire
                </Text>
                {(recap?.errors || []).filter((item) => item.type === 'vocabulary').map((item, index) => <Text key={`vocab-${index}`} style={styles.recapAnswer}>{item.original} → {item.correction} · {item.explanation}</Text>)}

                <Text style={[styles.sectionTitle, styles.recapSpacing]}>Pour continuer</Text>
                {(recap?.tips || ['Refais le même scénario pour te sentir plus à l’aise.']).map((item, index) => <Text key={`tip-${index}`} style={styles.recapAnswer}>• {item}</Text>)}
                {lastAnswer ? (
                  <Text style={[styles.recapAnswer, styles.answerPreview]}>
                    Ta réponse : {lastAnswer}
                  </Text>
                ) : null}
              </View>

              <PrimaryButton
                label="Refaire une session"
                onPress={repeatSession}
              />
              <SecondaryButton
                label="Retour à l’accueil"
                onPress={() => showScreen(getHomeScreen())}
              />
            </View>
          )}

          {screen === 'profile' && user && (
            <View style={styles.card}>
              <Text style={styles.eyebrow}>MON PROFIL</Text>
              <Text style={styles.pageTitle}>{user.name}</Text>
              <Text style={styles.bodyText}>{user.email}</Text>

              {user.role === 'student' && (
                <>
                  <View style={styles.infoCard}>
                    <Text style={styles.infoLabel}>Langue de pratique</Text>
                    <Text style={styles.infoValue}>Options à venir</Text>
                    <Text style={styles.infoLabel}>Niveau</Text>
                    <Text style={styles.infoValue}>{level}</Text>
                  </View>

                  <Text style={styles.sectionTitle}>Modifier mes préférences</Text>
                  <Text style={styles.fieldLabel}>Langue de pratique</Text>
                  <View style={styles.disabledOption} accessibilityState={{ disabled: true }}>
                    <Text style={styles.disabledOptionText}>Options à venir</Text>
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
                </>
              )}

              <SecondaryButton
                label="Retour à l’accueil"
                onPress={() => showScreen(getHomeScreen())}
              />
              <Pressable onPress={handleLogout} style={styles.logoutButton}>
                <Text style={styles.logoutText}>Se déconnecter</Text>
              </Pressable>
            </View>
          )}
        </View>
      </ScrollView>
      </KeyboardAvoidingView>
    </LocaleContext.Provider>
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
  const locale = useContext(LocaleContext)
  return (
    <View style={styles.fieldContainer}>
      <Text style={styles.fieldLabel}>{label}</Text>
      <TextInput
        value={value}
        onChangeText={onChangeText}
        placeholder={translate(locale, placeholder)}
        style={[styles.input, locale === 'ar' && styles.rtlInput]}
        secureTextEntry={secureTextEntry}
        keyboardType={keyboardType}
        autoCapitalize={autoCapitalize}
        autoCorrect={autoCorrect}
      />
    </View>
  )
}

function MenuCard({ title, description, onPress }) {
  const locale = useContext(LocaleContext)
  return (
    <Pressable onPress={onPress} style={styles.menuCard}>
      <View style={styles.menuCardText}>
        <Text style={styles.menuTitle}>{title}</Text>
        <Text style={styles.menuDescription}>{description}</Text>
      </View>
      <Text style={styles.menuArrow}>{locale === 'ar' ? '‹' : '›'}</Text>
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
  rtl: {
    direction: 'rtl',
  },
  rtlRow: {
    flexDirection: 'row-reverse',
  },
  rtlInput: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
  languageRow: {
    flexDirection: 'row',
    gap: 8,
    marginTop: 10,
    marginBottom: 8,
  },
  languageButton: {
    flex: 1,
    minHeight: 46,
    paddingHorizontal: 6,
    borderWidth: 1.5,
    borderColor: '#D1D5DB',
    borderRadius: 13,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: COLORS.white,
  },
  languageButtonSelected: {
    backgroundColor: COLORS.navy,
    borderColor: COLORS.navy,
  },
  languageButtonText: {
    color: COLORS.muted,
    fontSize: 15,
    fontWeight: '700',
  },
  languageButtonTextSelected: {
    color: COLORS.white,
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
  demoNotice: {
    color: COLORS.muted,
    fontSize: 12,
    lineHeight: 18,
    marginTop: 12,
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
  disabledOption: {
    minHeight: 54,
    borderWidth: 1.5,
    borderColor: COLORS.border,
    borderRadius: 13,
    backgroundColor: COLORS.light,
    justifyContent: 'center',
    paddingHorizontal: 15,
    marginTop: 8,
    marginBottom: 12,
  },
  disabledOptionText: {
    color: COLORS.muted,
    fontSize: 15,
    fontWeight: '600',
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
  metricGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    marginBottom: 16,
  },
  metricCard: {
    flexGrow: 1,
    flexBasis: 170,
    backgroundColor: COLORS.white,
    borderColor: COLORS.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 16,
  },
  metricValue: {
    color: COLORS.navy,
    fontSize: 29,
    fontWeight: '800',
    marginTop: 12,
  },
  metricCaption: {
    color: COLORS.muted,
    fontSize: 13,
    lineHeight: 19,
    marginTop: 6,
  },
  dashboardGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 14,
    marginBottom: 14,
  },
  dashboardPanel: {
    flexGrow: 1,
    flexBasis: 270,
    backgroundColor: COLORS.white,
    borderColor: COLORS.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 18,
    marginBottom: 14,
  },
  placeholderText: {
    color: COLORS.muted,
    backgroundColor: '#F8FAFC',
    borderRadius: 14,
    padding: 14,
    fontSize: 14,
    lineHeight: 21,
    marginTop: 16,
  },
  placeholderGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 10,
    marginTop: 8,
  },
  placeholderTile: {
    flexGrow: 1,
    flexBasis: 150,
    backgroundColor: '#F8FAFC',
    borderRadius: 14,
    padding: 14,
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
  conversationTools: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginTop: 12,
  },
  suggestionGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginTop: 12,
  },
  suggestionCard: {
    flexGrow: 1,
    flexBasis: 160,
    minHeight: 70,
    justifyContent: 'center',
    backgroundColor: COLORS.white,
    borderColor: '#D1D5DB',
    borderWidth: 1,
    borderRadius: 14,
    padding: 12,
  },
  micButton: {
    width: 52,
    minHeight: 52,
    borderWidth: 1.5,
    borderColor: COLORS.border,
    borderRadius: 14,
    backgroundColor: COLORS.white,
    alignItems: 'center',
    justifyContent: 'center',
  },
  micButtonText: {
    fontSize: 19,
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
  answerPreview: {
    marginTop: 14,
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
