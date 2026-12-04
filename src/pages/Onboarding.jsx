import { useState } from 'react'
import { ArrowRight, ArrowLeft } from 'lucide-react'

const MODES = [
  {
    id: 'learn',
    num: '01',
    title: 'Aprender desde el inicio',
    text: 'Empieza en Explorador, con conceptos básicos y ejemplos paso a paso.',
  },
  {
    id: 'test',
    num: '02',
    title: 'Comprobar mis conocimientos',
    text: 'Salta a los cuestionarios y descubre qué dominas y qué debes reforzar.',
  },
]

export default function Onboarding({ initialName = '', onComplete, onBack }) {
  const [step, setStep] = useState(1)
  const [name, setName] = useState(initialName)
  const [mode, setMode] = useState('learn')
  const [goal, setGoal] = useState('probabilidad')

  return (
    <div className="onb">
      <div className="onb-top">
        <div className="brand-mark">BG</div>
        <strong>BetGo</strong>
      </div>

      <div className="onb-wrap">
        {step === 1 ? (
          <>
            <div>
              <p className="onb-step">PASO 1 DE 2 · CONOCERTE</p>
              <h1>¿Cuál es tu punto de partida?</h1>
              <p className="onb-sub">Elige cómo quieres comenzar. Te acompañamos con una ruta de aprendizaje.</p>
            </div>

            <div>
              <p className="onb-label">¿Cómo te llamas?</p>
              <input
                className="input"
                style={{ maxWidth: 420 }}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Tu nombre"
                autoComplete="name"
              />
            </div>

            <div>
              <p className="onb-label">¿Cómo quieres empezar?</p>
              <div className="onb-cards">
                {MODES.map((m) => (
                  <button
                    key={m.id}
                    type="button"
                    className={`onb-card ${mode === m.id ? 'selected' : ''}`}
                    onClick={() => setMode(m.id)}
                  >
                    <span className="onb-radio" aria-hidden="true" />
                    <span className="num">{m.num}</span>
                    <h3>{m.title}</h3>
                    <p>{m.text}</p>
                  </button>
                ))}
              </div>
            </div>

            <div className="onb-actions">
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => name.trim() && setStep(2)}
                disabled={!name.trim()}
              >
                Continuar <ArrowRight size={15} />
              </button>
              {onBack ? (
                <button type="button" className="btn btn-ghost" onClick={onBack}>
                  <ArrowLeft size={15} /> Volver
                </button>
              ) : null}
            </div>
          </>
        ) : (
          <>
            <div>
              <p className="onb-step">PASO 2 DE 2 · TU META</p>
              <h1>¿Qué te interesa dominar?</h1>
              <p className="onb-sub">
                Esto ordena tu ruta inicial. Podrás cambiar de enfoque en cualquier momento desde Ajustes.
              </p>
            </div>

            <div>
              <p className="onb-label">Elige tu objetivo principal</p>
              <div className="onb-cards">
                {[
                  { id: 'probabilidad', num: '01', title: 'Probabilidad y cuotas', text: 'Entender qué significan las cuotas, la probabilidad implícita y el valor esperado.' },
                  { id: 'estadistica', num: '02', title: 'Estadística deportiva', text: 'Leer promedios, tendencias, rendimiento y comparar equipos con datos.' },
                ].map((m) => (
                  <button
                    key={m.id}
                    type="button"
                    className={`onb-card ${goal === m.id ? 'selected' : ''}`}
                    onClick={() => setGoal(m.id)}
                  >
                    <span className="onb-radio" aria-hidden="true" />
                    <span className="num">{m.num}</span>
                    <h3>{m.title}</h3>
                    <p>{m.text}</p>
                  </button>
                ))}
              </div>
            </div>

            <div className="onb-actions">
              <button type="button" className="btn btn-primary" onClick={() => onComplete({ name: name.trim(), mode, goal })}>
                Comenzar en BetGO <ArrowRight size={15} />
              </button>
              <button type="button" className="btn btn-ghost" onClick={() => setStep(1)}>
                <ArrowLeft size={15} /> Atrás
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
