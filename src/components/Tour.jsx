import { useEffect, useState } from 'react'
import { ChevronRight, Compass, Sparkles } from 'lucide-react'

const STEPS = [
  {
    selector: '[data-tour="brand"]',
    title: 'Bienvenido a BetGO',
    text: 'Tu plataforma de aprendizaje en probabilidad, estadística y análisis deportivo. Todo el progreso queda guardado en tu cuenta.',
    place: 'right',
  },
  {
    selector: '[data-tour="nav"]',
    title: 'Navegación lateral',
    text: 'Desde aquí accedes a Scores, Aprendizaje, Simulación, Ranking, Misiones y más. El menú es retráctil: usa el botón de la esquina para colapsarlo.',
    place: 'right',
  },
  {
    selector: '[data-tour="stats"]',
    title: 'Tu nivel y racha',
    text: 'Ganas XP al completar lecciones, quizzes, misiones y simulaciones. Cada nivel se calcula solo con XP acumulado.',
    place: 'bottom',
  },
  {
    selector: '[data-tour="learn"]',
    title: 'Aprendizaje por ventanas',
    text: 'Elige una ruta y se abrirá su contenido en una ventana. Cada lección tiene cuestionario con corrección y XP inmediato.',
    place: 'right',
  },
  {
    selector: '[data-tour="chat"]',
    title: 'Asistente BetGo',
    text: 'Si tienes dudas sobre cuotas, probabilidad o cualquier módulo, el asistente te orienta sin salir de la app.',
    place: 'left',
  },
]

const ADMIN_STEP = {
  selector: '[data-tour="admin"]',
  title: 'Panel de administración',
  text: 'Como administrador gestionas usuarios, contenido educativo, partidos y gamificación con operaciones CRUD completas.',
  place: 'right',
}

export default function Tour({ isAdmin, onDone }) {
  const [step, setStep] = useState(0)
  const [rect, setRect] = useState(null)
  const steps = isAdmin ? [...STEPS, ADMIN_STEP] : STEPS
  const current = steps[step]

  useEffect(() => {
    const el = document.querySelector(current.selector)
    if (!el) {
      setRect(null)
      return
    }
    const update = () => {
      const r = el.getBoundingClientRect()
      setRect({ top: r.top, left: r.left, width: r.width, height: r.height })
    }
    update()
    window.addEventListener('resize', update)
    return () => window.removeEventListener('resize', update)
  }, [current])

  function next() {
    if (step + 1 >= steps.length) onDone()
    else setStep(step + 1)
  }

  const cardPos = (() => {
    if (!rect) return { top: '50%', left: '50%', transform: 'translate(-50%, -50%)', maxWidth: 420 }
    const gap = 18
    if (current.place === 'right') return { top: Math.max(16, rect.top), left: rect.left + rect.width + gap, maxWidth: 380 }
    if (current.place === 'left') return { top: Math.max(16, rect.top), left: Math.max(16, rect.left - 380 - gap), maxWidth: 380 }
    return { top: rect.top + rect.height + gap, left: Math.max(16, Math.min(rect.left, window.innerWidth - 420)), maxWidth: 400 }
  })()

  return (
    <div className="tour-root" role="dialog" aria-label="Recorrido de bienvenida">
      <div className="tour-veil" onClick={onDone} />
      {rect ? (
        <div
          className="tour-spot"
          style={{ top: rect.top - 6, left: rect.left - 6, width: rect.width + 12, height: rect.height + 12 }}
        />
      ) : null}
      <div className="tour-card" style={cardPos}>
        <div className="row" style={{ gap: 10, marginBottom: 10 }}>
          <span className="tour-badge">
            <Sparkles size={13} />
          </span>
          <span className="muted small">
            Recorrido · {step + 1} de {steps.length}
          </span>
        </div>
        <h3 style={{ fontSize: 18, marginBottom: 8 }}>{current.title}</h3>
        <p className="muted" style={{ fontSize: 13.5, lineHeight: 1.6 }}>
          {current.text}
        </p>
        <div className="row-between" style={{ marginTop: 18 }}>
          <button type="button" className="btn btn-ghost btn-sm" onClick={onDone}>
            Omitir recorrido
          </button>
          <button type="button" className="btn btn-primary btn-sm" onClick={next}>
            {step + 1 >= steps.length ? (
              <>
                <Compass size={14} /> Comenzar
              </>
            ) : (
              <>
                Siguiente <ChevronRight size={14} />
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}
