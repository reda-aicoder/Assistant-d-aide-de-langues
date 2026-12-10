import { useI18n } from '@shared/i18n/I18nContext.jsx'

export function TeacherDashboard({ classInfo, students = [] }) {
  const { t } = useI18n()
  const studentCount = students.length

  const stats = [
    {
      label: t('studentsInClass'),
      value: studentCount,
      description: t('enrolledStudents'),
    },
    {
      label: t('sessionsCompleted'),
      value: '—',
      description: t('backendPending'),
    },
    {
      label: t('commonErrors'),
      value: '—',
      description: t('recapAnalysisPending'),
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
    </section>
  )
}
