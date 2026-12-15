import { useEffect, useRef, useState } from 'react'
import { MessageCircle, Send, X, Sparkles, Loader2 } from 'lucide-react'
import { api } from '../api/client.js'

export default function Chatbot() {
  const [open, setOpen] = useState(false)
  const [input, setInput] = useState('')
  const [msgs, setMsgs] = useState([])
  const [busy, setBusy] = useState(false)
  const endRef = useRef(null)

  useEffect(() => {
    if (!open || msgs.length) return
    api
      .get('/chat')
      .then((rows) => {
        const history = (Array.isArray(rows) ? rows : rows.items || []).slice(-20).flatMap((r) => [
          { from: 'user', text: r.mensaje },
          { from: 'bot', text: r.respuesta },
        ])
        setMsgs([
          {
            from: 'bot',
            text: 'Hola. Soy el asistente BetGo. Puedo explicarte cuotas, probabilidad, XP, el simulador o las rutas de aprendizaje. ¿Sobre qué quieres aprender?',
          },
          ...history,
        ])
      })
      .catch(() =>
        setMsgs([
          {
            from: 'bot',
            text: 'Hola. Soy el asistente BetGo. Puedo explicarte cuotas, probabilidad, XP, el simulador o las rutas de aprendizaje. ¿Sobre qué quieres aprender?',
          },
        ]),
      )
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open])

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [msgs, open])

  async function send(e) {
    e.preventDefault()
    const text = input.trim()
    if (!text || busy) return
    const historial = msgs
      .filter((m) => m.text && !m.welcome)
      .slice(-6)
      .map((m) => ({ rol: m.from === 'user' ? 'usuario' : 'asistente', texto: m.text.slice(0, 200) }))
    setMsgs((prev) => [...prev, { from: 'user', text }])
    setInput('')
    setBusy(true)
    try {
      const r = await api.post('/ai/assistant', { mensaje: text, historial })
      setMsgs((prev) => [
        ...prev,
        { from: 'bot', text: r.respuesta, fuentes: r.fuentes || [], proveedor: r.proveedor },
      ])
    } catch (e) {
      if (e.status === 503 || e.network) {
        try {
          const r2 = await api.post('/chat', { mensaje: text })
          setMsgs((prev) => [
            ...prev,
            { from: 'bot', text: r2.respuesta, fuentes: [], proveedor: 'reglas' },
          ])
        } catch {
          setMsgs((prev) => [
            ...prev,
            { from: 'bot', text: 'No pude procesar la consulta ahora mismo. Inténtalo de nuevo en unos segundos.' },
          ])
        }
      } else {
        setMsgs((prev) => [...prev, { from: 'bot', text: e.message || 'No pude procesar la consulta.' }])
      }
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <button type="button" className="chat-fab" data-tour="chat" onClick={() => setOpen((v) => !v)} aria-label="Abrir asistente BetGo">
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
                {m.from === 'bot' && (m.fuentes?.length || m.proveedor) ? (
                  <div className="muted" style={{ marginTop: 8, fontSize: 10.5, lineHeight: 1.5 }}>
                    {m.proveedor === 'llm' ? 'Asistente IA · con fuentes' : m.proveedor === 'recuperacion_local' ? 'Asistente · contenido del curso' : m.proveedor === 'conversacion_local' ? 'Asistente · conversación' : m.proveedor === 'reglas' ? 'Respaldo de reglas' : null}
                    {m.fuentes?.length ? (
                      <div>
                        Fuentes: {m.fuentes.map((f) => f.titulo).filter(Boolean).join(' · ')}
                      </div>
                    ) : null}
                  </div>
                ) : null}
              </div>
            ))}
            {busy ? (
              <div className="chat-bubble bot">
                <Loader2 size={13} className="spin" /> Pensando…
              </div>
            ) : null}
            <div ref={endRef} />
          </div>
          <form className="chat-form" onSubmit={send}>
            <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Escribe tu consulta..." aria-label="Mensaje" maxLength={300} />
            <button type="submit" className="btn btn-primary btn-sm" aria-label="Enviar" disabled={busy}>
              <Send size={15} />
            </button>
          </form>
        </section>
      ) : null}
    </>
  )
}
