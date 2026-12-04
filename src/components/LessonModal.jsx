import { useMemo, useState } from 'react'
import { CheckCircle2, XCircle, ArrowRight, BookOpen } from 'lucide-react'
import { Modal, Button, ProgressBar, Tag } from './ui.jsx'

export default function LessonModal({ lesson, route, onClose, onComplete, alreadyDone }) {
  const [phase, setPhase] = useState('read') // read | quiz | done
  const [current, setCurrent] = useState(0)
  const [answers, setAnswers] = useState([])
  const quiz = lesson?.quiz || []
  const question = quiz[current]

  const score = useMemo(() => answers.filter((a, i) => a === quiz[i]?.correct).length, [answers, quiz])

  if (!lesson) return null

  function choose(idx) {
    if (answers[current] != null) return
    const next = [...answers]
    next[current] = idx
    setAnswers(next)
    setTimeout(() => {
      if (current + 1 < quiz.length) setCurrent(current + 1)
      else {
        const finalScore = next.filter((a, i) => a === quiz[i]?.correct).length
        onComplete(lesson.id, finalScore, quiz.length)
        setPhase('done')
      }
    }, 550)
  }

  return (
    <Modal open onClose={onClose} label={lesson.title}>
      <div className="row-between" style={{ marginBottom: 14 }}>
        <div>
          <p className="eyebrow">{route?.title} · Lección</p>
          <h3>{lesson.title}</h3>
          <p className="muted small" style={{ marginTop: 6 }}>
            {lesson.minutes} min {alreadyDone ? '· Ya completada' : ''}
          </p>
        </div>
        <Tag tone="mint">
          <BookOpen size={11} /> {phase === 'read' ? 'Contenido' : phase === 'quiz' ? 'Cuestionario' : 'Resultado'}
        </Tag>
      </div>

      {phase === 'read' ? (
        <>
          <div className="stack" style={{ marginBottom: 18 }}>
            {lesson.body.map((p, i) => (
              <p key={i} style={{ color: 'var(--muted)', fontSize: 14.2 }}>
                {p}
              </p>
            ))}
          </div>
          <div className="row-between">
            <span className="muted small">{lesson.summary}</span>
            <Button onClick={() => setPhase('quiz')}>
              Responder cuestionario <ArrowRight size={15} />
            </Button>
          </div>
        </>
      ) : null}

      {phase === 'quiz' && question ? (
        <>
          <div className="row-between" style={{ marginBottom: 14 }}>
            <span className="muted small">
              Pregunta {current + 1} de {quiz.length}
            </span>
            <span className="muted small">+5 XP por acierto</span>
          </div>
          <ProgressBar value={((current + (answers[current] != null ? 1 : 0)) / quiz.length) * 100} thin />
          <h4 style={{ margin: '18px 0 14px', fontSize: 16.5, lineHeight: 1.4 }}>{question.q}</h4>
          <div>
            {question.options.map((opt, idx) => {
              const selected = answers[current] === idx
              const revealed = answers[current] != null
              const isCorrect = idx === question.correct
              let cls = 'quiz-option'
              if (revealed && isCorrect) cls += ' correct'
              else if (revealed && selected) cls += ' wrong'
              else if (selected) cls += ' selected'
              return (
                <button key={idx} type="button" className={cls} onClick={() => choose(idx)} disabled={revealed}>
                  <span className="row" style={{ justifyContent: 'space-between' }}>
                    {opt}
                    {revealed && isCorrect ? <CheckCircle2 size={16} color="var(--mint)" /> : null}
                    {revealed && selected && !isCorrect ? <XCircle size={16} color="var(--danger)" /> : null}
                  </span>
                </button>
              )
            })}
          </div>
        </>
      ) : null}

      {phase === 'done' ? (
        <div className="stack" style={{ marginTop: 8 }}>
          <div className="card" style={{ textAlign: 'center', padding: 26 }}>
            <p className="eyebrow" style={{ color: 'var(--accent)' }}>
              Cuestionario completado
            </p>
            <h3 style={{ fontSize: 30, margin: '8px 0' }}>
              {score} / {quiz.length}
            </h3>
            <p className="muted">
              {score === quiz.length
                ? '¡Perfecto! Has dominado esta lección.'
                : score >= quiz.length / 2
                  ? 'Buen trabajo. Revisa los conceptos y vuelve a intentarlo cuando quieras.'
                  : 'Repasa la lección y vuelve a intentarlo: aprender es iterar.'}
            </p>
            <div className="row" style={{ justifyContent: 'center', marginTop: 16 }}>
              <span className="chip chip-accent">+{10 + score * 5 + (score === quiz.length ? 15 : 0)} XP</span>
            </div>
          </div>
          <Button block onClick={onClose}>
            Continuar
          </Button>
        </div>
      ) : null}
    </Modal>
  )
}
