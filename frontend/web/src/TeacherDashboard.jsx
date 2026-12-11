import { useEffect, useState } from 'react'
import { api } from './api.js'
import { useI18n } from '@shared/i18n/I18nContext.jsx'

export function TeacherDashboard({ classInfo }) {
  const { t } = useI18n()
  const [dashboard, setDashboard] = useState(null)
  const [scenarios, setScenarios] = useState([])
  const [assignments, setAssignments] = useState([])
  const [language, setLanguage] = useState('fr')
  const [title, setTitle] = useState('')
  const [openingMessage, setOpeningMessage] = useState('')
  const [description, setDescription] = useState('')
  const [scenarioId, setScenarioId] = useState('')
  const [dueDate, setDueDate] = useState('')
  const [busy, setBusy] = useState(false)
  const [feedback, setFeedback] = useState('')

  useEffect(() => {
    let active = true
    if (!classInfo?.id) return () => { active = false }
    Promise.all([api.getDashboard(classInfo.id), api.listScenarios({ class_id: classInfo.id }), api.getClassAssignments(classInfo.id)])
      .then(([stats, items, assigned]) => { if (active) { setDashboard(stats); setScenarios(items); setAssignments(assigned) } })
      .catch((error) => { if (active) setFeedback(error.message || t('genericError')) })
    return () => { active = false }
  }, [classInfo?.id, t])

  async function submitScenario(event) {
    event.preventDefault()
    setBusy(true); setFeedback('')
    try {
      const created = await api.createScenario({ title, language, min_level: 'A1', description, agent_instruction: '', opening_message: openingMessage, vocabulary: [], class_id: classInfo.id })
      setScenarios((current) => [...current, created]); setTitle(''); setOpeningMessage(''); setDescription('')
    } catch (error) { setFeedback(error.message || t('genericError')) }
    finally { setBusy(false) }
  }

  async function submitAssignment(event) {
    event.preventDefault()
    if (!scenarioId || !dueDate) return
    setBusy(true); setFeedback('')
    try {
      const created = await api.createAssignment(classInfo.id, { scenario_id: scenarioId, due_date: new Date(dueDate).toISOString() })
      setAssignments((current) => [...current, created])
    } catch (error) { setFeedback(error.message || t('genericError')) }
    finally { setBusy(false) }
  }

  async function downloadReport() {
    setBusy(true); setFeedback('')
    try {
      const blob = await api.downloadReport(classInfo.id)
      const url = URL.createObjectURL(blob)
      const anchor = document.createElement('a'); anchor.href = url; anchor.download = 'rapport.pdf'; anchor.click()
      URL.revokeObjectURL(url)
    } catch (error) { setFeedback(error.message || t('genericError')) }
    finally { setBusy(false) }
  }

  async function removeScenario(id) {
    setBusy(true); setFeedback('')
    try { await api.deleteScenario(id); setScenarios((items) => items.filter((item) => item.id !== id)) }
    catch (error) { setFeedback(error.message || t('genericError')) }
    finally { setBusy(false) }
  }

  async function editScenario(item) {
    const nextTitle = window.prompt(t('scenarioTitle'), item.title)
    if (!nextTitle?.trim() || nextTitle === item.title) return
    setBusy(true); setFeedback('')
    try {
      const updated = await api.updateScenario(item.id, { title: nextTitle.trim(), language: item.language, min_level: item.min_level || 'A1', description: item.description || '', agent_instruction: item.agent_instruction || '', opening_message: item.opening_message || item.title, vocabulary: item.vocabulary || [], class_id: item.class_id || classInfo.id })
      setScenarios((items) => items.map((scenario) => scenario.id === item.id ? updated : scenario))
    } catch (error) { setFeedback(error.message || t('genericError')) }
    finally { setBusy(false) }
  }

  if (!classInfo) return <section className="mt-8 rounded-2xl bg-slate-50 p-5"><h2 className="font-bold">{t('dashboardTitle')}</h2><p className="mt-2 text-sm text-slate-600">{t('emptyClass')}</p></section>

  return <section className="mt-8 space-y-6">
    <header><p className="text-sm font-semibold uppercase tracking-widest text-[#203B63]">{t('teacherSpace')}</p><h2 className="mt-2 text-2xl font-bold">{t('dashboardTitle')}</h2><p className="mt-2 text-sm text-slate-600">{t('dashboardIntro')}</p></header>
    <div className="grid gap-4 sm:grid-cols-3">{[[t('studentsInClass'), dashboard?.students_count ?? '—'], [t('sessionsCompleted'), dashboard?.sessions_count ?? '—'], [t('activeStudents'), dashboard?.active_students_7d ?? '—']].map(([label, value]) => <article key={label} className="rounded-2xl border border-[#B8CDED] bg-white p-5"><p className="text-sm text-slate-600">{label}</p><p className="mt-3 text-3xl font-bold text-[#203B63]">{value}</p></article>)}</div>
    <div className="grid gap-5 lg:grid-cols-2">
      <section className="rounded-2xl border border-[#B8CDED] p-5"><h3 className="text-lg font-bold">{t('studentsInClass')}</h3><div className="mt-3 space-y-2">{(dashboard?.students || []).map((student) => <article key={student.id} className="rounded-xl bg-slate-50 p-3"><strong>{student.name}</strong><span className="ms-2 text-sm text-slate-600">{t('studentSessions', { count: student.sessions })}</span><p className="text-sm text-slate-600">{student.last_activity ? new Date(student.last_activity).toLocaleString() : t('noActivity')}</p>{student.struggling && <span className="text-sm font-semibold text-amber-800">{t('needsSupport')}</span>}</article>)}{dashboard?.students?.length === 0 && <p className="text-sm text-slate-500">{t('noStudents')}</p>}</div></section>
      <section className="rounded-2xl border border-[#B8CDED] p-5"><h3 className="text-lg font-bold">{t('commonErrors')}</h3><div className="mt-3 space-y-2">{(dashboard?.top_errors || []).map((error) => <p key={error.category} className="rounded-xl bg-slate-50 p-3">{error.label} · {error.count} · {error.percent_students}%</p>)}{dashboard?.top_errors?.length === 0 && <p className="text-sm text-slate-500">{t('noErrors')}</p>}</div></section>
    </div>
    <section className="rounded-2xl border border-[#B8CDED] p-5"><div className="flex flex-wrap items-center justify-between gap-3"><h3 className="text-lg font-bold">{t('scenarios')}</h3><button className="rounded-xl border px-4 py-2 text-sm font-semibold text-[#203B63]" disabled={busy} onClick={downloadReport} type="button">{t('pdfReport')}</button></div>
      <form className="mt-4 grid gap-3 sm:grid-cols-2" onSubmit={submitScenario}><input className="rounded-xl border px-3 py-2" placeholder={t('scenarioTitle')} required value={title} onChange={(e) => setTitle(e.target.value)} /><select className="rounded-xl border px-3 py-2" value={language} onChange={(e) => setLanguage(e.target.value)}><option value="fr">Français</option><option value="en">English</option></select><input className="rounded-xl border px-3 py-2 sm:col-span-2" placeholder={t('scenarioOpening')} required value={openingMessage} onChange={(e) => setOpeningMessage(e.target.value)} /><textarea className="rounded-xl border px-3 py-2 sm:col-span-2" placeholder={t('scenarioDescription')} value={description} onChange={(e) => setDescription(e.target.value)} /><button className="rounded-xl bg-[#203B63] px-4 py-2 font-semibold text-white disabled:opacity-50" disabled={busy}>{t('createScenario')}</button></form>
      <div className="mt-4 space-y-2">{scenarios.map((item) => <div key={item.id} className="flex items-center justify-between gap-3 rounded-xl bg-slate-50 p-3"><span><strong>{item.title}</strong> · {item.language} · {item.min_level}</span><div className="flex gap-3"><button className="text-sm font-semibold text-[#203B63]" disabled={busy} onClick={() => editScenario(item)} type="button">{t('edit')}</button><button className="text-sm font-semibold text-red-700" disabled={busy} onClick={() => removeScenario(item.id)} type="button">{t('delete')}</button></div></div>)}</div>
    </section>
    <section className="rounded-2xl border border-[#B8CDED] p-5"><h3 className="text-lg font-bold">{t('assignments')}</h3><form className="mt-4 flex flex-wrap gap-3" onSubmit={submitAssignment}><select className="min-w-48 rounded-xl border px-3 py-2" required value={scenarioId} onChange={(e) => setScenarioId(e.target.value)}><option value="">{t('chooseScenario')}</option>{scenarios.map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}</select><input aria-label={t('dueDate')} className="rounded-xl border px-3 py-2" required type="datetime-local" value={dueDate} onChange={(e) => setDueDate(e.target.value)} /><button className="rounded-xl bg-[#203B63] px-4 py-2 font-semibold text-white disabled:opacity-50" disabled={busy}>{t('createAssignment')}</button></form><div className="mt-4 space-y-2">{assignments.map((item) => <p key={item.id} className="rounded-xl bg-slate-50 p-3">{scenarios.find((scenario) => scenario.id === item.scenario_id)?.title || item.scenario_id} · {new Date(item.due_date).toLocaleString()}</p>)}</div></section>
    {feedback && <p aria-live="polite" className="rounded-xl bg-amber-50 p-3 text-sm text-amber-900">{feedback}</p>}
  </section>
}
