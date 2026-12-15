import { useEffect, useState } from 'react'
import { Sparkles, BookOpen, AlertTriangle, Loader2, RefreshCw } from 'lucide-react'
import { api } from '../api/client.js'
import { Card, Tag, Button, EmptyState } from '../components/ui.jsx'

export default function Recommendations({ onOpenLesson }) {
  const [state, setState] = useState({ status: 'loading', data: null, error: null })

  const load = async () => {
    setState({ status: 'loading', data: null, error: null })
    try {
      const data = await api.get('/ai/recommendations')
      setState({ status: 'ok', data, error: null })
    } catch (e) {
      setState({ status: 'error', data: null, error: e.message })
    }
  }

  useEffect(() => {
    load().catch(() => {})
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <Card>
      <div className="row-between" style={{ marginBottom: 12 }}>
        <div>
          <p className="eyebrow">
            <Sparkles size={12} style={{ verticalAlign: -2 }} /> Aprendizaje personalizado
          </p>
          <h3 style={{ fontSize: 17 }}>Refuerzo recomendado</h3>
        </div>
        <Button variant="ghost" size="sm" onClick={load} aria-label="Actualizar recomendaciones">
          <RefreshCw size={14} />
        </Button>
      </div>

      {state.status === 'loading' ? (
        <p className="muted small">
          <Loader2 size={14} className="spin" /> Analizando tu progreso…
        </p>
      ) : null}

      {state.status === 'error' ? (
        <p className="muted small" style={{ color: 'var(--danger)' }}>
          <AlertTriangle size={13} style={{ verticalAlign: -2 }} /> {state.error}
        </p>
      ) : null}

      {state.status === 'ok' && state.data ? (
        <>
          {state.data.temas_debiles?.length ? (
            <div className="row" style={{ gap: 8, flexWrap: 'wrap', marginBottom: 12 }}>
              {state.data.temas_debiles.map((t) => (
                <span key={t.tema} className="chip chip-accent">
                  {t.tema} · {Math.round(t.tasa_acierto * 100)}% acierto
                </span>
              ))}
            </div>
          ) : null}

          {state.data.recomendaciones?.length ? (
            <div className="stack" style={{ gap: 9 }}>
              {state.data.recomendaciones.slice(0, 5).map((r, i) => {
                const clickable = r.tipo === 'leccion' && r.id && onOpenLesson
                const RowTag = clickable ? 'button' : 'div'
                return (
                  <RowTag
                    key={i}
                    {...(clickable ? { type: 'button', onClick: () => onOpenLesson(r.id) } : {})}
                    className="lesson-row"
                    style={clickable ? undefined : { cursor: 'default' }}
                  >
                    <span className="match-logo match-logo-fallback" aria-hidden="true">
                      <BookOpen size={14} />
                    </span>
                    <span className="meta">
                      <strong>{r.titulo}</strong>
                      <small>{r.razon}</small>
                    </span>
                    <Tag tone="lime">{r.tipo === 'leccion' ? 'Lección' : 'Ejercicio'}</Tag>
                  </RowTag>
                )
              })}
            </div>
          ) : (
            <EmptyState title="Sin refuerzos pendientes" text="Tu progreso actual no muestra temas débiles. ¡Sigue así!" />
          )}

          {state.data.explicacion ? (
            <p className="muted small" style={{ marginTop: 12 }}>
              {state.data.explicacion}
            </p>
          ) : null}
        </>
      ) : null}
    </Card>
  )
}
