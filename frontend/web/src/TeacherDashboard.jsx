export function TeacherDashboard({ classInfo, students = [] }) {
  const studentCount = students.length

  const stats = [
    {
      label: 'Élèves dans la classe',
      value: studentCount,
      description: 'Nombre d’élèves inscrits',
    },
    {
      label: 'Sessions réalisées',
      value: '—',
      description: 'Disponible après connexion au backend',
    },
    {
      label: 'Erreurs fréquentes',
      value: '—',
      description: 'Disponible après analyse des récapitulatifs',
    },
  ]

  return (
    <section className="mt-8 space-y-6">
      <div>
        <p className="text-sm font-semibold uppercase tracking-widest text-[#203B63]">
          Espace enseignant
        </p>

        <h2 className="mt-2 text-2xl font-bold text-slate-900">
          Tableau de bord
        </h2>

        <p className="mt-2 text-sm leading-6 text-slate-600">
          Suivez l’activité de votre classe et accompagnez les élèves dans
          leur apprentissage.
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
            Ma classe
          </h3>

          {classInfo ? (
            <div className="mt-4 rounded-xl bg-slate-50 p-4">
              <p className="text-sm text-slate-500">Nom de la classe</p>
              <p className="mt-1 font-semibold text-[#203B63]">
                {classInfo.name || 'Classe sans nom'}
              </p>

              {classInfo.join_code && (
                <div className="mt-4">
                  <p className="text-sm text-slate-500">
                    Code à partager aux élèves
                  </p>
                  <p className="mt-1 text-xl font-bold tracking-widest text-[#203B63]">
                    {classInfo.join_code}
                  </p>
                </div>
              )}

              <p className="mt-4 text-sm text-slate-600">
                {studentCount === 0
                  ? 'Aucun élève inscrit pour le moment.'
                  : `${studentCount} élève(s) inscrit(s).`}
              </p>
            </div>
          ) : (
            <p className="mt-4 rounded-xl bg-slate-50 p-4 text-sm text-slate-500">
              Créez une classe pour commencer le suivi des élèves.
            </p>
          )}
        </section>

        <section className="rounded-2xl border border-[#B8CDED] bg-white p-5">
          <h3 className="text-lg font-bold text-slate-900">
            Activité récente
          </h3>

          <p className="mt-2 text-sm leading-6 text-slate-600">
            Les sessions récentes et les récapitulatifs des élèves seront
            affichés ici.
          </p>

          <div className="mt-4 rounded-xl bg-slate-50 p-4 text-sm text-slate-500">
            Les données d’activité seront disponibles après la connexion au
            backend.
          </div>
        </section>
      </div>

      <section className="rounded-2xl border border-[#B8CDED] bg-white p-5">
        <h3 className="text-lg font-bold text-slate-900">
          Gestion pédagogique
        </h3>

        <p className="mt-2 text-sm leading-6 text-slate-600">
          Les outils de gestion seront activés au fur et à mesure de
          l’intégration des fonctionnalités.
        </p>

        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <div className="rounded-xl bg-slate-50 p-4">
            <p className="font-semibold text-slate-800">Scénarios</p>
            <p className="mt-1 text-sm text-slate-500">
              Gestion à connecter au backend.
            </p>
          </div>

          <div className="rounded-xl bg-slate-50 p-4">
            <p className="font-semibold text-slate-800">Devoirs</p>
            <p className="mt-1 text-sm text-slate-500">
              Attribution à connecter au backend.
            </p>
          </div>

          <div className="rounded-xl bg-slate-50 p-4">
            <p className="font-semibold text-slate-800">Rapport PDF</p>
            <p className="mt-1 text-sm text-slate-500">
              Export à connecter au backend.
            </p>
          </div>
        </div>
      </section>
    </section>
  )
}