import { useState } from 'react'
import { api } from './api.js'
import { LanguageSelector, useI18n } from '@shared/i18n/I18nContext.jsx'
import { ScenarioPicker } from './ScenarioPicker.jsx'
import { TeacherDashboard } from './TeacherDashboard.jsx'

function App() {
  const { t } = useI18n()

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
  const [students, setStudents] = useState([])
  const [feedback, setFeedback] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const isRegistering = mode === 'register'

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
      setUser(result.user)
    } catch {
      setFeedback(t('genericError'))
    } finally {
      setIsLoading(false)
    }
  }

  async function handleCreateClass(event) {
    event.preventDefault()
    setFeedback('')
    setIsLoading(true)

    try {
      const result = await api.createClass({ name: className })

      const created = {
        id: result.id,
        name: className,
        join_code: result.join_code,
      }

      setClassInfo(created)
      setStudents(await api.getStudents(result.id))
    } catch {
      setFeedback(t('genericError'))
    } finally {
      setIsLoading(false)
    }
  }

  async function handleJoinClass(event) {
    event.preventDefault()
    setFeedback('')
    setIsLoading(true)

    try {
      await api.joinClass({
        join_code: joinCode.trim().toUpperCase(),
      })

      const classes = await api.listClasses()
      setClassInfo(classes[0] || { name: '' })
    } catch (error) {
      setFeedback(
        error.code === 'NOT_FOUND' ? t('invalidCode') : t('genericError'),
      )
    } finally {
      setIsLoading(false)
    }
  }

  function handleLogout() {
    localStorage.removeItem('access_token')
    setUser(null)
    setClassInfo(null)
    setFeedback('')
    setPassword('')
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
              <ScenarioPicker classInfo={classInfo} />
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

export default App