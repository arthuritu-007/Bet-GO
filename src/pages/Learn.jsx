import { useMemo, useState } from 'react'
import { Compass, ChartNoAxesCombined, Brain, Layers, Target, Lock, CheckCircle2, PlayCircle } from 'lucide-react'
import { routes } from '../data/content.js'
import LessonModal from '../components/LessonModal.jsx'
import { PageHeader, Card, ProgressBar, Tag, Button } from '../components/ui.jsx'
import { formatNumber } from '../utils/format.js'

const iconMap = { compass: Compass, chart: ChartNoAxesCombined, brain: Brain, layers: Layers, target: Target }

export default function Learn({ state, onCompleteLesson, search }) {
  const [openLesson, setOpenLesson] = useState(null) // {lesson, route}
  const q = (search || '').toLowerCase()

  const routeProgress = useMemo(() => {
    return routes.map((r) => {
      const done = r.lessons.filter((l) => state.completedLessons.includes(l.id)).length
      return { ...r, done, total: r.lessons.length, percent: (done / r.lessons.length) * 100 }
    })
  }, [state.completedLessons])

  function isUnlocked(routeIndex) {
    if (routeIndex === 0) return true
    const prev = routeProgress[routeIndex - 1]
    return prev.done > 0
  }

  const filtered = routeProgress.filter((r) => !q || `${r.title} ${r.description}`.toLowerCase().includes(q))

  return (
    <>
      <PageHeader
        eyebrow="Rutas de aprendizaje"
        title="Aprende con criterio"
        description="Cinco rutas progresivas: de los fundamentos a la simulación con saldo virtual. Completa lecciones, responde cuestionarios y gana XP."
      />

      <div className="grid-2" style={{ marginBottom: 28 }}>
        {filtered.map((route, idx) => {
          const Icon = iconMap[route.icon] || Compass
          const unlocked = isUnlocked(routes.findIndex((r) => r.id === route.id))
          return (
            <Card key={route.id} className="route-card" hover>
              <div className="route-head">
                <div className="row">
                  <div className="route-icon" style={{ color: route.color }}>
                    <Icon size={20} />
                  </div>
                  <div>
                    <Tag tone={unlocked ? 'lime' : 'neutral'}>{route.tag}</Tag>
                    <h3 style={{ marginTop: 8 }}>{route.title}</h3>
                  </div>
                </div>
                {!unlocked ? <Lock size={16} color="var(--muted-2)" /> : null}
              </div>
              <p>{route.description}</p>
              <div>
                <div className="row-between" style={{ marginBottom: 7 }}>
                  <span className="muted small">
                    {route.done} de {route.total} lecciones
                  </span>
                  <span className="muted small">{Math.round(route.percent)}%</span>
                </div>
                <ProgressBar value={route.percent} tone="mint" thin />
              </div>
            </Card>
          )
        })}
      </div>

      {routes.map((route, idx) => {
        const unlocked = isUnlocked(idx)
        return (
          <section key={route.id} style={{ marginBottom: 30 }}>
            <div className="section-head">
              <div>
                <p className="eyebrow">
                  {route.tag} · {route.title}
                </p>
                <h2 style={{ fontSize: 19 }}>{route.description}</h2>
              </div>
            </div>
            {route.lessons.map((lesson) => {
              const done = state.completedLessons.includes(lesson.id)
              const result = state.quizResults[lesson.id]
              return (
                <button
                  key={lesson.id}
                  type="button"
                  className={`lesson-row ${!unlocked ? 'locked' : ''}`}
                  disabled={!unlocked}
                  onClick={() => unlocked && setOpenLesson({ lesson, route })}
                >
                  <span className={`lesson-check ${done ? 'done' : ''}`}>{done ? <CheckCircle2 size={15} /> : null}</span>
                  <span className="meta">
                    <strong>{lesson.title}</strong>
                    <small>
                      {lesson.summary} · {lesson.minutes} min
                      {result ? ` · Quiz ${result.correct}/${result.total}` : ''}
                    </small>
                  </span>
                  {done ? <Tag tone="mint">Completada</Tag> : unlocked ? <PlayCircle size={18} color="var(--accent)" /> : <Lock size={15} color="var(--muted-2)" />}
                </button>
              )
            })}
          </section>
        )
      })}

      <Card>
        <div className="row-between" style={{ flexWrap: 'wrap', gap: 12 }}>
          <div>
            <p className="eyebrow">Ejemplo guiado</p>
            <h3 style={{ fontSize: 18 }}>¿Qué significa una cuota de 2.00?</h3>
            <p className="muted small" style={{ marginTop: 6, maxWidth: 520 }}>
              Con un stake virtual de 100 BG, el retorno total sería 200 BG (100 de ganancia neta). La probabilidad implícita
              es 50%. Este es el tipo de razonamiento que practicas en cada lección.
            </p>
          </div>
          <Button onClick={() => routes[0] && setOpenLesson({ lesson: routes[0].lessons[1], route: routes[0] })}>
            Ver lección de ejemplo
          </Button>
        </div>
      </Card>

      {openLesson ? (
        <LessonModal
          lesson={openLesson.lesson}
          route={openLesson.route}
          alreadyDone={state.completedLessons.includes(openLesson.lesson.id)}
          onClose={() => setOpenLesson(null)}
          onComplete={onCompleteLesson}
        />
      ) : null}
    </>
  )
}
