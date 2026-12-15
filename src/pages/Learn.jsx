import { useState } from 'react'
import { Compass, ChartNoAxesCombined, Brain, Layers, Target, Lock, CheckCircle2, PlayCircle, ArrowRight, Loader2, Award } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api } from '../api/client.js'
import { PageHeader, Card, ProgressBar, Tag, Button } from '../components/ui.jsx'
import Ventana from '../components/Ventana.jsx'
import Recommendations from '../components/Recommendations.jsx'

const iconMap = { compass: Compass, chart: ChartNoAxesCombined, brain: Brain, layers: Layers, target: Target }

export default function Learn({ user, notify, onXp, search }) {
  const courses = useApi('/courses')
  const [openRoute, setOpenRoute] = useState(null) // course id
  const [lessonId, setLessonId] = useState(null) // lesson id inside window
  const [answers, setAnswers] = useState({})
  const [result, setResult] = useState(null)
  const [busy, setBusy] = useState(false)
  const q = (search || '').toLowerCase()

  const list = Array.isArray(courses.data) ? courses.data : courses.data?.items || []
  const route = list.find((c) => c.id === openRoute) || null
  const detail = useApi(openRoute ? `/courses/${openRoute}` : '/courses', [openRoute])
  const lessonData = useApi(lessonId ? `/lessons/${lessonId}` : '/courses', [lessonId])
  const lesson = lessonData.data?.id ? lessonData.data : null

  const filtered = list.filter((c) => !q || `${c.titulo} ${c.descripcion}`.toLowerCase().includes(q))

  function openLesson(id) {
    setLessonId(id)
    setAnswers({})
    setResult(null)
  }

  async function openRecommended(lessonId) {
    try {
      const l = await api.get(`/lessons/${lessonId}`)
      if (l?.curso_id) {
        setOpenRoute(l.curso_id)
        openLesson(lessonId)
      } else {
        notify?.('No se pudo ubicar la lección recomendada')
      }
    } catch (e) {
      notify?.(e.message || 'No se pudo abrir la lección recomendada')
    }
  }

  function backToRoute() {
    setLessonId(null)
    setResult(null)
    setAnswers({})
    detail.reload()
    courses.reload()
  }

  function closeAll() {
    setOpenRoute(null)
    setLessonId(null)
    setResult(null)
    setAnswers({})
  }

  async function submitQuiz() {
    if (!lesson) return
    const respuestas = lesson.preguntas.map((p, i) => answers[i])
    if (respuestas.some((a) => a === undefined)) {
      notify?.('Responde todas las preguntas antes de enviar')
      return
    }
    setBusy(true)
    try {
      const r = await api.post(`/lessons/${lesson.id}/complete`, { respuestas })
      setResult(r)
      notify?.(`Quiz corregido: ${r.correct}/${r.total} · +${r.xpGained} XP`)
      onXp?.()
    } catch (e) {
      notify?.(e.message)
    } finally {
      setBusy(false)
    }
  }

  const totalLessons = list.reduce((a, c) => a + (c.lecciones_count ?? c.lessons?.length ?? 0), 0)
  const doneLessons = list.reduce((a, c) => a + (c.completadas_count ?? 0), 0)

  return (
    <>
      <PageHeader
        eyebrow="Rutas de aprendizaje"
        title="Aprende con criterio"
        description="Cinco rutas progresivas. Al seleccionar una ruta se abre su contenido en una ventana: lecciones, cuestionarios y XP sin saturar la página."
      />

      <div style={{ marginBottom: 22 }}>
        <Recommendations onOpenLesson={openRecommended} />
      </div>

      <div className="grid-2" style={{ marginBottom: 28 }}>
        {filtered.map((course) => {
          const codeIcon = {
            fundamentos: 'compass',
            probabilidad: 'chart',
            estadistica: 'brain',
            analisis: 'layers',
            simulacion: 'target',
          }
          const Icon = iconMap[codeIcon[course.codigo]] || Compass
          const pct = course.lecciones_count ? Math.round(((course.completadas_count || 0) / course.lecciones_count) * 100) : 0
          const unlocked = user.xp >= (course.xp_minimo || 0)
          return (
            <Card key={course.id} className="route-card" hover onClick={() => unlocked && setOpenRoute(course.id)}>
              <div className="route-head">
                <div className="row">
                  <div className="route-icon">
                    <Icon size={20} />
                  </div>
                  <div>
                    <Tag tone={unlocked ? 'lime' : 'neutral'}>Nivel {course.orden}</Tag>
                    <h3 style={{ marginTop: 8 }}>{course.titulo}</h3>
                  </div>
                </div>
                {unlocked ? <PlayCircle size={18} color="var(--accent)" /> : <Lock size={16} color="var(--muted-2)" />}
              </div>
              <p>{course.descripcion}</p>
              <div>
                <div className="row-between" style={{ marginBottom: 7 }}>
                  <span className="muted small">
                    {course.completadas_count || 0} de {course.lecciones_count || 0} lecciones
                  </span>
                  <span className="muted small">{pct}%</span>
                </div>
                <ProgressBar value={pct} tone="mint" thin />
              </div>
            </Card>
          )
        })}
      </div>

      <Card>
        <div className="row-between" style={{ flexWrap: 'wrap', gap: 12 }}>
          <div>
            <p className="eyebrow">Progreso global</p>
            <h3 style={{ fontSize: 17 }}>
              {doneLessons} de {totalLessons || '—'} lecciones completadas
            </h3>
          </div>
          <span className="chip chip-accent">
            <Award size={13} /> {user.xp} XP acumulados
          </span>
        </div>
      </Card>

      {/* Ventana de ruta / lección */}
      <Ventana
        open={!!openRoute}
        onClose={closeAll}
        onBack={lesson ? backToRoute : null}
        eyebrow={lesson ? 'Lección' : 'Ruta de aprendizaje'}
        title={lesson ? lesson.titulo : route?.titulo || ''}
        subtitle={lesson ? `${lesson.minutos} min · ${lesson.resumen}` : route?.descripcion}
        size="lg"
        footer={
          lesson ? (
            result ? (
              <Button onClick={backToRoute}>
                Volver a las lecciones <ArrowRight size={14} />
              </Button>
            ) : (
              <Button onClick={submitQuiz} disabled={busy}>
                {busy ? <Loader2 size={15} className="spin" /> : null} Enviar respuestas
              </Button>
            )
          ) : (
            <Button variant="secondary" onClick={closeAll}>
              Cerrar ventana
            </Button>
          )
        }
      >
        {!lesson ? (
          detail.loading ? (
            <span className="muted small">
              <Loader2 size={14} className="spin" /> Cargando ruta…
            </span>
          ) : (
            (detail.data?.lecciones || []).map((l) => (
              <button key={l.id} type="button" className={`lesson-row ${l.completada ? '' : ''}`} onClick={() => openLesson(l.id)}>
                <span className={`lesson-check ${l.completada ? 'done' : ''}`}>{l.completada ? <CheckCircle2 size={15} /> : null}</span>
                <span className="meta">
                  <strong>{l.titulo}</strong>
                  <small>
                    {l.resumen} · {l.minutos} min
                    {l.quiz_total ? ` · Quiz ${l.quiz_correct ?? 0}/${l.quiz_total}` : ''}
                  </small>
                </span>
                {l.completada ? <Tag tone="mint">Completada</Tag> : <PlayCircle size={17} color="var(--accent)" />}
              </button>
            ))
          )
        ) : lessonData.loading ? (
          <span className="muted small">
            <Loader2 size={14} className="spin" /> Cargando lección…
          </span>
        ) : (
          <>
            <div className="stack" style={{ marginBottom: 20 }}>
              {(lesson.contenido || '').split('\n').filter(Boolean).map((p, i) => (
                <p key={i} style={{ color: 'var(--muted)', fontSize: 14.2 }}>
                  {p}
                </p>
              ))}
            </div>

            <p className="eyebrow">Cuestionario</p>
            {(lesson.preguntas || []).map((p, i) => (
              <div key={p.id} style={{ marginBottom: 18 }}>
                <p style={{ fontWeight: 600, marginBottom: 10 }}>
                  {i + 1}. {p.enunciado}
                </p>
                {[p.opcion_a, p.opcion_b, p.opcion_c, p.opcion_d].map((opt, idx) => {
                  const selected = answers[i] === idx
                  const revealed = !!result
                  const isCorrect = result && idx === p.correcta
                  let cls = 'quiz-option'
                  if (revealed && isCorrect) cls += ' correct'
                  else if (revealed && selected) cls += ' wrong'
                  else if (selected) cls += ' selected'
                  return (
                    <button
                      key={idx}
                      type="button"
                      className={cls}
                      disabled={revealed}
                      onClick={() => setAnswers((a) => ({ ...a, [i]: idx }))}
                    >
                      <span className="row" style={{ justifyContent: 'space-between' }}>
                        {opt}
                        {revealed && isCorrect ? <CheckCircle2 size={16} color="var(--mint)" /> : null}
                      </span>
                    </button>
                  )
                })}
              </div>
            ))}

            {result ? (
              <div className="card" style={{ textAlign: 'center', padding: 22, marginTop: 8 }}>
                <p className="eyebrow" style={{ color: 'var(--accent)' }}>
                  Cuestionario corregido
                </p>
                <h3 style={{ fontSize: 28, margin: '8px 0' }}>
                  {result.correct} / {result.total}
                </h3>
                <p className="muted">
                  {result.correct === result.total
                    ? '¡Perfecto! Has dominado esta lección.'
                    : result.correct >= result.total / 2
                      ? 'Buen trabajo. Puedes repetir el quiz para mejorar tu puntuación.'
                      : 'Repasa la lección y vuelve a intentarlo: aprender es iterar.'}
                </p>
                <div className="row" style={{ justifyContent: 'center', marginTop: 14 }}>
                  <span className="chip chip-accent">+{result.xpGained} XP</span>
                  <span className="chip">Nivel {result.nivel}</span>
                </div>
              </div>
            ) : null}
          </>
        )}
      </Ventana>
    </>
  )
}
