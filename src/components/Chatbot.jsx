import { useEffect, useRef, useState } from 'react'
import { MessageCircle, Send, X, Sparkles } from 'lucide-react'

const SCRIPT = [
  {
    keys: ['cuota', 'decimal', 'odds'],
    answer:
      'La cuota decimal indica el pago total por cada unidad apostada (virtual). Ganancia neta = stake × (cuota − 1). Por ejemplo, cuota 2.00 con 100 BG devuelve 200 BG si aciertas. En la ruta de Fundamentos tienes una lección completa sobre esto.',
  },
  {
    keys: ['probabilidad', 'implícita', 'implicita'],
    answer:
      'La probabilidad implícita es 1 / cuota. Una cuota de 2.00 implica 50%. Si sumas las implícitas de todos los resultados superas 100%: ese exceso es el margen del mercado. Lo practicas en la ruta de Probabilidad.',
  },
  {
    keys: ['xp', 'nivel', 'experiencia'],
    answer:
      'Ganas XP al completar lecciones (+10), acertar preguntas (+5 cada una), finalizar misiones (+15), ejecutar simulaciones (+20) y mantener tu racha (+10/día). Tu nivel se calcula solo con XP: Nivel 1 desde 0 XP, Nivel 5 desde 2.500 XP y así hasta Nivel 10.',
  },
  {
    keys: ['saldo', 'virtual', 'bg', 'dinero'],
    answer:
      'El saldo BG es 100% virtual: no se deposita, no se retira ni tiene valor monetario. Sirve para practicar la gestión de una banca y la disciplina de proceso. BetGO no ofrece apuestas con dinero real.',
  },
  {
    keys: ['simula', 'simulación', 'simulacion'],
    answer:
      'En Simulación eliges un partido, un resultado, un stake virtual y ejecutas el escenario. El sistema registra el resultado, ajusta tu saldo BG y te otorga XP. El objetivo es aprender de tus decisiones, no ganar dinero.',
  },
  {
    keys: ['mision', 'misión', 'racha'],
    answer:
      'Las misiones diarias te dan objetivos concretos (lecciones, quizzes, simulaciones) y XP extra al reclamarlas. La racha cuenta los días consecutivos que practicas: mantenla para bonificar tu progreso.',
  },
  {
    keys: ['fantasy'],
    answer:
      'El módulo Fantasy es educativo: armas un once virtual con presupuesto, analizas forma y rendimiento de jugadores y publicas tu plantilla para ganar XP. No hay premios en dinero.',
  },
  {
    keys: ['hola', 'buenas', 'ayuda', 'help'],
    answer:
      'Hola. Soy el asistente BetGo. Puedo explicarte cuotas, probabilidad, XP, el simulador o las rutas de aprendizaje. ¿Sobre qué quieres aprender?',
  },
]

const FALLBACK =
  'Todavía estoy aprendiendo esa consulta. Prueba con: "¿Qué es una cuota decimal?", "¿Cómo funcionan los XP?", "¿Qué es la probabilidad implícita?" o "¿Cómo uso el simulador?".'

function answerFor(text) {
  const t = text.toLowerCase()
  for (const item of SCRIPT) {
    if (item.keys.some((k) => t.includes(k))) return item.answer
  }
  return FALLBACK
}

export default function Chatbot() {
  const [open, setOpen] = useState(false)
  const [input, setInput] = useState('')
  const [msgs, setMsgs] = useState([
    {
      from: 'bot',
      text: 'Hola. Soy el asistente BetGo. Puedo explicarte conceptos de probabilidad, cuotas, XP y el simulador virtual. ¿En qué te ayudo?',
    },
  ])
  const endRef = useRef(null)

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [msgs, open])

  function send(e) {
    e.preventDefault()
    const text = input.trim()
    if (!text) return
    setMsgs((prev) => [...prev, { from: 'user', text }, { from: 'bot', text: answerFor(text) }])
    setInput('')
  }

  return (
    <>
      <button type="button" className="chat-fab" onClick={() => setOpen((v) => !v)} aria-label="Abrir asistente BetGo">
        {open ? <X size={22} /> : <MessageCircle size={22} />}
      </button>
      {open ? (
        <section className="chat-panel" aria-label="Chatbot BetGo">
          <header className="chat-head">
            <div>
              <strong>Asistente BetGo</strong>
              <div>
                <small>
                  <Sparkles size={11} style={{ verticalAlign: -1 }} /> Ayuda contextual
                </small>
              </div>
            </div>
            <button type="button" className="btn btn-ghost btn-sm" onClick={() => setOpen(false)} aria-label="Cerrar chat">
              <X size={16} />
            </button>
          </header>
          <div className="chat-msgs">
            {msgs.map((m, i) => (
              <div key={i} className={`chat-bubble ${m.from}`}>
                {m.text}
              </div>
            ))}
            <div ref={endRef} />
          </div>
          <form className="chat-form" onSubmit={send}>
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Escribe tu consulta..."
              aria-label="Mensaje"
            />
            <button type="submit" className="btn btn-primary btn-sm" aria-label="Enviar">
              <Send size={15} />
            </button>
          </form>
        </section>
      ) : null}
    </>
  )
}
