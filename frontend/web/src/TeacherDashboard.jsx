import { useEffect, useState } from 'react'
import { api } from './api.js'
import { useI18n } from '@shared/i18n/I18nContext.jsx'

export function TeacherDashboard({ classInfo, students = [] }) {
  const { t } = useI18n()
  const studentCount = students.length
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const classId = classInfo?.id

  useEffect(() => {
    setData(null)
    setError('')
    if (classId) api.getDashboard(classId).then(setData).catch((e) => setError(e.message))
  }, [classId])

  async function downloadReport() {
    try {
      const url = URL.createObjectURL(await api.getReport(classId))
      const link = document.createElement('a')
      link.href = url
      link.download = 'rapport.pdf'
      link.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      setError(e.message)
    }
  }

  const stats = [
    {
      label: t('studentsInClass'),
      value: studentCount,
      description: t('enrolledStudents'),
    },
    {
      label: t('sessionsCompleted'),
      value: data?.sessions_count ?? '—',
      description: '',
    },
    {
      label: t('commonErrors'),
      value: data?.top_errors[0]?.label ?? '—',
      description: '',
    },
  ]

  return (
    <section className="mt-8 space-y-6">
      <div>
        <p className="text-sm font-semibold uppercase tracking-widest text-[#203B63]">
          {t('teacherSpace')}
        </p>

        <h2 className="mt-2 text-2xl font-bold text-slate-900">
          {t('dashboardTitle')}
        </h2>

        <p className="mt-2 text-sm leading-6 text-slate-600">
          {t('dashboardIntro')}
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {stats.map((stat) => (
          <article
            className="rounded-2xl border border-[#B8CDED] bg-white p-5"
            key={stat.label}
          >
            <p className="text-sm font-medium text-slate-600">
              {stat.label}
            </p>

            <p className="mt-3 text-3xl font-bold text-[#203B63]">
              {stat.value}
            </p>

            <p className="mt-2 text-sm leading-5 text-slate-500">
              {stat.description}
            </p>
          </article>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-2xl border border-[#B8CDED] bg-white p-5">
          <h3 className="text-lg font-bold text-slate-900">
            {t('myClass')}
          </h3>

          {classInfo ? (
            <div className="mt-4 rounded-xl bg-slate-50 p-4">
              <p className="text-sm text-slate-500">{t('dashboardClassName')}</p>
              <p className="mt-1 font-semibold text-[#203B63]">
                {classInfo.name || t('unnamedClass')}
              </p>

              {classInfo.join_code && (
                <div className="mt-4">
                  <p className="text-sm text-slate-500">
                    {t('shareCode')}
                  </p>
                  <p className="mt-1 text-xl font-bold tracking-widest text-[#203B63]">
                    {classInfo.join_code}
                  </p>
                </div>
              )}

              <p className="mt-4 text-sm text-slate-600">
                {studentCount === 0
                  ? t('noStudents')
                  : t('studentsCount', { count: studentCount })}
              </p>
            </div>
          ) : (
            <p className="mt-4 rounded-xl bg-slate-50 p-4 text-sm text-slate-500">
              {t('emptyClass')}
            </p>
          )}
        </section>

        <section className="rounded-2xl border border-[#B8CDED] bg-white p-5">
          <h3 className="text-lg font-bold text-slate-900">
            {t('recentActivity')}
          </h3>

          <p className="mt-2 text-sm leading-6 text-slate-600">
            {t('recentActivityText')}
          </p>

          <div className="mt-4 rounded-xl bg-slate-50 p-4 text-sm text-slate-500">
            {t('activityBackendPending')}
          </div>
        </section>
      </div>

      <section className="rounded-2xl border border-[#B8CDED] bg-white p-5">
        <h3 className="text-lg font-bold text-slate-900">
          {t('teachingTools')}
        </h3>

        <p className="mt-2 text-sm leading-6 text-slate-600">
          {t('teachingToolsText')}
        </p>

        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <div className="rounded-xl bg-slate-50 p-4">
            <p className="font-semibold text-slate-800">{t('scenarios')}</p>
            <p className="mt-1 text-sm text-slate-500">
              {t('managementBackendPending')}
            </p>
          </div>

          <div className="rounded-xl bg-slate-50 p-4">
            <p className="font-semibold text-slate-800">{t('assignments')}</p>
            <p className="mt-1 text-sm text-slate-500">
              {t('assignmentBackendPending')}
            </p>
          </div>

          <div className="rounded-xl bg-slate-50 p-4">
            <p className="font-semibold text-slate-800">{t('pdfReport')}</p>
            <p className="mt-1 text-sm text-slate-500">
              {t('exportBackendPending')}
            </p>
          </div>
        </div>
      </section>
      {error && <p className="text-sm text-red-700">{error}</p>}
      {data && (
        <div className="rounded-2xl border border-[#B8CDED] bg-white p-5 text-sm text-slate-700">
          <ul className="space-y-1">
            {data.students.map((s) => (
              <li key={s.id}>{s.name} : {s.sessions} sessions, {s.errors_per_session} erreurs/session</li>
            ))}
            {data.top_errors.map((e) => (
              <li key={e.category}>{e.label} : {e.count}</li>
            ))}
          </ul>
          <button className="mt-4 rounded-xl bg-[#203B63] px-4 py-2 font-semibold text-white" onClick={downloadReport} type="button">PDF</button>
        </div>
      )}
    </section>
  )
}
