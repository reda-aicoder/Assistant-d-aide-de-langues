import { useEffect, useRef, useState } from 'react'
import { api } from './api.js'
import { LanguageSelector, useI18n } from '@shared/i18n/I18nContext.jsx'
import { ScenarioPicker } from './ScenarioPicker.jsx'
import { TeacherDashboard } from './TeacherDashboard.jsx'

function App() {
  const { t } = useI18n()
  const sessionGeneration = useRef(0)

  const [mode, setMode] = useState('login')
  const [role, setRole] = useState('student')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [consentConfirmed, setConsentConfirmed] = useState(false)

  const [user, setUser] = useState(null)
  const [className, setClassName] = useState('')
  const [joinCode, setJoinCode] = useState('')
  const [classInfo, setClassInfo] = useState(null)
  const [studentSection, setStudentSection] = useState('home')
  const [studentLevel, setStudentLevel] = useState('A1')
  const [students, setStudents] = useState([])
  const [teacherClasses, setTeacherClasses] = useState([])
  const [feedback, setFeedback] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [studentAssignments, setStudentAssignments] = useState([])
  const [studentSessions, setStudentSessions] = useState([])
  const [activeAssignment, setActiveAssignment] = useState(null)
  const [historyLoading, setHistoryLoading] = useState(false)
  const [historyDetail, setHistoryDetail] = useState(null)

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) return
    let active = true
    api.getMe().then(async (currentUser) => {
      if (!active) return
      setUser(currentUser)
      const classes = await api.listClasses()
      if (!active) return
      if (currentUser.role === 'teacher') setTeacherClasses(classes)
      if (classes.length) setClassInfo(classes[0])
    }).catch(() => localStorage.removeItem('access_token'))
    return () => { active = false }
  }, [])

  useEffect(() => {
    function expireSession() {
      clearAccountState()
      setFeedback(t('sessionExpired'))
    }
    window.addEventListener('api-unauthorized', expireSession)
    return () => window.removeEventListener('api-unauthorized', expireSession)
  }, [t])

  useEffect(() => {
    if (!user || user.role !== 'student' || !classInfo?.id) return
    let active = true
    Promise.all([api.getMyAssignments(), api.getMySessions()]).then(([assignments, sessions]) => {
      if (!active) return
      setStudentAssignments(assignments)
      setStudentSessions(sessions)
    }).catch((error) => { if (active) setFeedback(error.message || t('genericError')) })
    return () => { active = false }
  }, [user, classInfo?.id, t])

  const isRegistering = mode === 'register'

  function clearAccountState() {
    sessionGeneration.current += 1
    setMode('login')
    setRole('student')
    setName('')
    setEmail('')
    setPassword('')
    setConsentConfirmed(false)
    setUser(null)
    setClassName('')
    setJoinCode('')
    setClassInfo(null)
    setStudentSection('home')
    setStudentLevel('A1')
    setStudents([])
    setTeacherClasses([])
    setFeedback('')
    setIsLoading(false)
    setStudentAssignments([])
    setStudentSessions([])
    setActiveAssignment(null)
  }

  async function handleAuth(event) {
    event.preventDefault()
    setFeedback('')

    if (isRegistering && role === 'student' && !consentConfirmed) {
      setFeedback(t('consentRequired'))
      return
    }

    setIsLoading(true)

    try {
      const result = isRegistering
        ? await api.register({
            name,
            email,
            password,
            role,
            consent_confirmed: role !== 'student' || consentConfirmed,
          })
        : await api.login({ email, password })

      localStorage.setItem('access_token', result.access_token)
      clearAccountState()
      setUser(result.user)
      const classes = await api.listClasses()
      if (result.user.role === 'teacher') setTeacherClasses(classes)
      if (classes.length) setClassInfo(classes[0])
      if (result.user.role === 'teacher') {
        setStudentSection('home')
      } else if (classes.length) {
        setStudentSection('home')
        const [assignments, sessions] = await Promise.all([api.getMyAssignments(), api.getMySessions()])
        setStudentAssignments(assignments)
        setStudentSessions(sessions)
      }
    } catch (error) {
      setFeedback(error.message || t('genericError'))
    } finally {
      setIsLoading(false)
    }
  }

  async function handleCreateClass(event) {
    event.preventDefault()
    setFeedback('')
    setIsLoading(true)
    const requestGeneration = sessionGeneration.current

    try {
      const result = await api.createClass({ name: className })

      const created = {
        id: result.id,
        name: className,
        join_code: result.join_code,
      }

      const nextStudents = await api.getStudents(result.id)
      if (requestGeneration !== sessionGeneration.current) return
      setTeacherClasses((items) => [...items, created])

      setClassInfo(created)
      setStudents(nextStudents)
    } catch (error) {
      if (requestGeneration === sessionGeneration.current) {
        setFeedback(error.message || t('genericError'))
      }
    } finally {
      if (requestGeneration === sessionGeneration.current) setIsLoading(false)
    }
  }

  async function handleJoinClass(event) {
    event.preventDefault()
    setFeedback('')
    setIsLoading(true)
    const requestGeneration = sessionGeneration.current

    try {
      const joined = await api.joinClass({
        join_code: joinCode.trim().toUpperCase(),
      })
      if (requestGeneration !== sessionGeneration.current) return
      setClassInfo(joined)
      setStudentSection('home')
    } catch (error) {
      if (requestGeneration === sessionGeneration.current) {
        setFeedback(error.code === 'NOT_FOUND' ? t('invalidCode') : error.message || t('genericError'))
      }
    } finally {
      if (requestGeneration === sessionGeneration.current) setIsLoading(false)
    }
  }

  function handleLogout() {
    localStorage.removeItem('access_token')
    clearAccountState()
  }

  async function openStudentSection(section) {
    setHistoryDetail(null)
    setStudentSection(section)
    if (section === 'conversations' || section === 'studentRecap') {
      setHistoryLoading(true)
      try { setStudentSessions(await api.getMySessions()) }
      catch (error) { setFeedback(error.message || t('genericError')) }
      finally { setHistoryLoading(false) }
    }
    if (section === 'assignments') {
      setHistoryLoading(true)
      try { setStudentAssignments(await api.getMyAssignments()) }
      catch (error) { setFeedback(error.message || t('genericError')) }
      finally { setHistoryLoading(false) }
    }
  }

  async function openHistoryDetail(id) {
    setHistoryLoading(true)
    try { setHistoryDetail(await api.getSession(id)) }
    catch (error) { setFeedback(error.message || t('genericError')) }
    finally { setHistoryLoading(false) }
  }

  const fieldClass =
    'mt-2 w-full rounded-xl border border-[#9DBAE0] bg-white px-4 py-3 outline-none focus:border-[#5F8CC8] focus:ring-2 focus:ring-[#5F8CC8]/20'

  if (user) {
    return (
      <main className="min-h-screen bg-slate-50 px-5 py-10 text-slate-800">
        <div className="mx-auto max-w-5xl">
          <header className="flex flex-wrap items-center justify-between gap-4">
            <p className="font-bold text-[#203B63]">{t('brand')}</p>

            <div className="flex items-center gap-3">
              <LanguageSelector />

              <button
                className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-[#203B63] transition-colors hover:border-[#203B63] hover:bg-[#203B63] hover:text-white"
                onClick={handleLogout}
                type="button"
              >
                {t('logout')}
              </button>
            </div>
          </header>

          <section className="mt-10 rounded-3xl border border-[#B8CDED] bg-white p-7 shadow-xl shadow-teal-900/5 sm:p-9">
            <p className="text-sm font-semibold uppercase tracking-widest text-[#203B63]">
              {user.role === 'teacher'
                ? t('teacherSpace')
                : t('studentSpace')}
            </p>

            <h1 className="mt-3 text-3xl font-bold text-slate-900">
              {t('greeting', { name: user.name })}
            </h1>

            {user.role === 'teacher' ? (
              <>
                {teacherClasses.length > 1 && <label className="mt-6 block text-sm font-semibold">{t('myClass')}<select className={`${fieldClass} max-w-md`} value={classInfo?.id || ''} onChange={(event) => setClassInfo(teacherClasses.find((item) => item.id === event.target.value) || null)}>{teacherClasses.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>}
                <form className="mt-8" onSubmit={handleCreateClass}>
                  <label
                    className="block text-sm font-semibold"
                    htmlFor="className"
                  >
                    {t('className')}
                  </label>

                  <input
                    className={fieldClass}
                    id="className"
                    onChange={(event) => setClassName(event.target.value)}
                    placeholder={t('classPlaceholder')}
                    required
                    value={className}
                  />

                  <button
                    className="mt-4 rounded-xl bg-[#203B63] px-5 py-3 font-semibold text-white hover:bg-[#172F4D] disabled:opacity-60"
                    disabled={isLoading}
                    type="submit"
                  >
                    {isLoading ? t('loading') : t('createClass')}
                  </button>

                  {classInfo && (
                    <div className="mt-6 rounded-2xl bg-[#F0F4FA] p-5">
                      <p className="font-semibold text-[#203B63]">
                        {classInfo.name}
                      </p>

                      <p className="mt-2 text-sm text-slate-700">
                        {t('shareCode')}
                      </p>

                      <p className="mt-1 text-2xl font-bold tracking-widest text-[#203B63]">
                        {classInfo.join_code}
                      </p>

                      <p className="mt-3 text-sm text-slate-600">
                        {t('studentsCount', { count: students.length })}
                      </p>
                    </div>
                  )}
                </form>

                <TeacherDashboard
                  classInfo={classInfo}
                  students={students}
                />
              </>
            ) : classInfo ? (
              studentSection === 'practice' ? (
                <div className="mt-8">
                  <button
                    className="mb-5 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-[#203B63] hover:border-[#203B63]"
                    onClick={() => setStudentSection('home')}
                    type="button"
                  >
                    {t('backToStudentHome')}
                  </button>
                  <ScenarioPicker key={activeAssignment?.id || 'practice'} classInfo={classInfo} initialLevel={studentLevel} assignment={activeAssignment} />
                </div>
              ) : studentSection === 'home' ? (
                <section className="mt-8 space-y-6">
                  <div>
                    <h2 className="text-2xl font-bold text-slate-900">{t('studentHomeTitle')}</h2>
                    <p className="mt-2 text-slate-600">{t('studentHomeIntro', { className: classInfo.name || t('unnamedClass') })}</p>
                  </div>

                  <div className="grid gap-4 sm:grid-cols-2">
                    <div className="rounded-2xl border border-[#B8CDED] bg-[#F6F9FD] p-5">
                      <p className="text-sm font-semibold text-slate-600">{t('practiceLanguage')}</p>
                      <p className="mt-2 text-lg font-bold text-[#203B63]">{t('optionsComingSoon')}</p>
                    </div>
                    <div className="rounded-2xl border border-[#B8CDED] bg-[#F6F9FD] p-5">
                      <label className="text-sm font-semibold text-slate-600" htmlFor="studentLevel">{t('yourLevel')}</label>
                      <select
                        className="mt-2 block w-full rounded-xl border border-[#9DBAE0] bg-white px-4 py-3 font-bold text-[#203B63] outline-none focus:border-[#5F8CC8] focus:ring-2 focus:ring-[#5F8CC8]/20"
                        id="studentLevel"
                        onChange={(event) => setStudentLevel(event.target.value)}
                        value={studentLevel}
                      >
                        {['A1', 'A2', 'B1', 'B2'].map((level) => <option key={level} value={level}>{level}</option>)}
                      </select>
                    </div>
                  </div>

                  <button
                    className="w-full rounded-2xl bg-[#203B63] px-6 py-5 text-lg font-bold text-white shadow-lg shadow-[#203B63]/15 transition-colors hover:bg-[#172F4D] sm:w-auto"
                    onClick={() => setStudentSection('practice')}
                    type="button"
                  >
                    {t('startSession')}
                  </button>

                  <div>
                    <h3 className="mb-4 text-xl font-bold text-slate-900">{t('yourSpace')}</h3>
                    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                      {[
                        ['conversations', 'conversationsDescription'],
                        ['studentRecap', 'recapDescription'],
                        ['assignments', 'assignmentBackendPending'],
                        ['profile', 'profileDescription'],
                      ].map(([section, description]) => (
                        <button
                          className="rounded-2xl border border-[#B8CDED] bg-white p-5 text-start transition hover:-translate-y-0.5 hover:border-[#5F8CC8] hover:shadow-lg focus:outline-none focus:ring-2 focus:ring-[#5F8CC8]"
                          key={section}
                          onClick={() => openStudentSection(section)}
                          type="button"
                        >
                          <span className="block font-bold text-[#203B63]">{t(section)}</span>
                          <span className="mt-2 block text-sm leading-6 text-slate-600">{t(description)}</span>
                        </button>
                      ))}
                    </div>
                  </div>

                  {studentAssignments.length > 0 && <div>
                    <h3 className="mb-3 text-xl font-bold text-slate-900">{t('assignments')}</h3>
                    <div className="grid gap-3 sm:grid-cols-2">{studentAssignments.map((item) => <article key={item.id} className="rounded-2xl border border-[#B8CDED] bg-white p-4">
                      <p className="font-semibold text-[#203B63]">{t('assignmentStatus')}: {item.status}</p>
                      <p className="mt-1 text-sm text-slate-600">{t('dueDate')}: {new Date(item.due_date).toLocaleString()}</p>
                      <button className="mt-3 rounded-xl bg-[#203B63] px-4 py-2 text-sm font-semibold text-white" onClick={() => { setActiveAssignment(item); setStudentSection('practice') }} type="button">{t('startAssignment')}</button>
                    </article>)}</div>
                  </div>}
                </section>
              ) : (
                <section className="mt-8 rounded-2xl border border-[#B8CDED] bg-white p-6 sm:p-8">
                  <button
                    className="mb-6 rounded-xl border border-slate-200 px-4 py-2 text-sm font-semibold text-[#203B63] hover:border-[#203B63]"
                    onClick={() => setStudentSection('home')}
                    type="button"
                  >
                    {t('backToStudentHome')}
                  </button>
                  <h2 className="text-2xl font-bold text-slate-900">{t(studentSection)}</h2>
                  {studentSection === 'profile' ? (
                    <div className="mt-5 grid gap-4 sm:grid-cols-2">
                      <InfoField label={t('name')} value={user.name} />
                      <InfoField label={t('email')} value={user.email} />
                      <InfoField label={t('myClass')} value={classInfo.name || t('unnamedClass')} />
                      <InfoField label={t('yourLevel')} value={studentLevel} />
                      <InfoField label={t('practiceLanguage')} value={t('optionsComingSoon')} />
                    </div>
                  ) : studentSection === 'conversations' || studentSection === 'studentRecap' || studentSection === 'assignments' ? (
                    <div className="mt-5 space-y-3">{historyLoading ? <p>{t('loading')}</p> : studentSection === 'assignments' ? studentAssignments.map((item) => <article key={item.id} className="rounded-xl bg-slate-50 p-4"><p className="font-semibold">{t('assignmentStatus')}: {item.status}</p><p className="mt-1 text-sm text-slate-600">{t('dueDate')}: {new Date(item.due_date).toLocaleString()}</p></article>) : <>{studentSessions.map((item) => <article key={item.session_id} className="rounded-xl bg-slate-50 p-4"><p className="font-semibold">{item.scenario?.title || t('conversations')} · {item.level}</p><p className="mt-1 text-sm text-slate-600">{new Date(item.created_at).toLocaleString()} · {item.status}</p>{item.recap && <><p className="mt-2 text-sm">{item.recap.summary}</p><p className="mt-1 text-sm font-semibold">{item.recap.encouragement}</p></>}<button className="mt-3 text-sm font-semibold text-[#203B63] underline" onClick={() => openHistoryDetail(item.session_id)} type="button">{t('viewConversation')}</button></article>)}{historyDetail && <article className="rounded-xl border border-[#B8CDED] p-4"><h3 className="font-bold">{historyDetail.scenario?.title}</h3>{(historyDetail.history || historyDetail.transcript || []).map((message, index) => <p className="mt-2 text-sm" key={`${message.role}-${index}`}><strong>{message.role}:</strong> {message.text}</p>)}</article>}</>}</div>
                  ) : (
                    <div className="mt-5 rounded-xl bg-slate-50 p-5">
                      <p className="font-semibold text-slate-800">{t('historyUnavailable')}</p>
                      <p className="mt-2 text-sm leading-6 text-slate-600">{t(studentSection === 'conversations' ? 'conversationsUnavailable' : 'recapsUnavailable')}</p>
                    </div>
                  )}
                </section>
              )
            ) : (
              <form className="mt-8" onSubmit={handleJoinClass}>
                <label
                  className="block text-sm font-semibold"
                  htmlFor="joinCode"
                >
                  {t('classCode')}
                </label>

                <input
                  className={`${fieldClass} max-w-sm uppercase tracking-widest`}
                  id="joinCode"
                  maxLength={6}
                  onChange={(event) => setJoinCode(event.target.value)}
                  placeholder={t('codePlaceholder')}
                  required
                  value={joinCode}
                />

                <button
                  className="mt-4 block rounded-xl bg-[#203B63] px-5 py-3 font-semibold text-white hover:bg-[#172F4D] disabled:opacity-60"
                  disabled={isLoading}
                  type="submit"
                >
                  {isLoading ? t('loading') : t('joinClass')}
                </button>
              </form>
            )}

            {feedback && (
              <p
                aria-live="polite"
                className="mt-5 rounded-xl bg-amber-50 px-4 py-3 text-sm text-amber-900"
              >
                {feedback}
              </p>
            )}
          </section>
        </div>
      </main>
    )
  }

  return (
    <main className="min-h-screen bg-slate-50 px-5 py-10 text-slate-800">
      <div className="mx-auto max-w-6xl">
        <header className="flex flex-wrap items-center justify-between gap-4">
          <p className="font-bold text-[#203B63]">{t('brand')}</p>
          <LanguageSelector />
        </header>

        <section className="mx-auto mt-12 grid max-w-5xl items-center gap-10 md:grid-cols-2">
          <div>
            <p className="font-semibold uppercase tracking-widest text-[#203B63]">
              {t('hero')}
            </p>

            <p className="mt-5 max-w-lg text-lg leading-8 text-slate-600">
              {t('heroText')}
            </p>
          </div>

          <form
            className="rounded-3xl border border-[#B8CDED] bg-white p-7 shadow-xl shadow-teal-900/5 sm:p-9"
            onSubmit={handleAuth}
          >
            <div className="mb-6 grid grid-cols-2 rounded-xl bg-slate-100 p-1">
              {['login', 'register'].map((item) => (
                <button
                  className={`rounded-lg px-3 py-2 text-sm font-semibold transition-colors hover:bg-[#203B63] hover:text-white ${
                    mode === item
                      ? 'bg-white text-[#203B63] shadow-sm'
                      : 'text-slate-600'
                  }`}
                  key={item}
                  onClick={() => {
                    setMode(item)
                    setFeedback('')
                  }}
                  type="button"
                >
                  {t(item)}
                </button>
              ))}
            </div>

            <h2 className="text-2xl font-bold text-slate-900">
              {isRegistering ? t('createAccount') : t('welcomeBack')}
            </h2>

            <p className="mt-2 text-sm leading-6 text-slate-600">
              {isRegistering ? t('registerHint') : t('loginHint')}
            </p>

            {isRegistering && (
              <>
                <label
                  className="mt-5 block text-sm font-semibold"
                  htmlFor="name"
                >
                  {t('name')}
                </label>

                <input
                  className={fieldClass}
                  id="name"
                  onChange={(event) => setName(event.target.value)}
                  required
                  value={name}
                />

                <label
                  className="mt-5 block text-sm font-semibold"
                  htmlFor="role"
                >
                  {t('role')}
                </label>

                <select
                  className={fieldClass}
                  id="role"
                  onChange={(event) => setRole(event.target.value)}
                  value={role}
                >
                  <option value="student">{t('student')}</option>
                  <option value="teacher">{t('teacher')}</option>
                </select>
              </>
            )}

            <label
              className="mt-5 block text-sm font-semibold"
              htmlFor="email"
            >
              {t('email')}
            </label>

            <input
              className={fieldClass}
              id="email"
              onChange={(event) => setEmail(event.target.value)}
              required
              type="email"
              value={email}
            />

            <label
              className="mt-5 block text-sm font-semibold"
              htmlFor="password"
            >
              {t('password')}
            </label>

            <input
              className={fieldClass}
              id="password"
              minLength={8}
              onChange={(event) => setPassword(event.target.value)}
              required
              type="password"
              value={password}
            />

            {isRegistering && role === 'student' && (
              <label className="mt-5 flex items-start gap-3 text-sm leading-6 text-slate-600">
                <input
                  checked={consentConfirmed}
                  className="mt-1 accent-[#203B63]"
                  onChange={(event) =>
                    setConsentConfirmed(event.target.checked)
                  }
                  type="checkbox"
                />

                <span>{t('consent')}</span>
              </label>
            )}

            {feedback && (
              <p
                aria-live="polite"
                className="mt-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-900"
              >
                {feedback}
              </p>
            )}

            <button
              className="mt-6 w-full rounded-xl bg-[#203B63] px-5 py-3 font-semibold text-white hover:bg-[#172F4D] disabled:opacity-60"
              disabled={isLoading}
              type="submit"
            >
              {isLoading
                ? t('loading')
                : isRegistering
                  ? t('registerButton')
                  : t('loginButton')}
            </button>
          </form>
        </section>
      </div>
    </main>
  )
}

function InfoField({ label, value }) {
  return (
    <div className="rounded-xl bg-slate-50 p-4">
      <p className="text-sm text-slate-500">{label}</p>
      <p className="mt-1 break-words font-semibold text-slate-800">{value || '—'}</p>
    </div>
  )
}

export default App
