import { useState } from 'react'
import { Sparkles, Loader2, AlertTriangle, Scale, BrainCircuit } from 'lucide-react'
import { api } from '../api/client.js'
import { Card, Tag, Button } from '../components/ui.jsx'

function ProbBar({ label, value, highlight }) {
  const pct = Math.round((value || 0) * 100)
  return (
    <div style={{ marginBottom: 10 }}>
      <div className="row-between" style={{ marginBottom: 5 }}>
        <span className="small" style={{ fontWeight: 600, color: highlight ? 'var(--accent)' : 'var(--text)' }}>{label}</span>
        <span className="small" style={{ color: highlight ? 'var(--accent)' : 'var(--muted)' }}>{pct}%</span>
      </div>
      <div className="progress thin">
        <span style={{ width: `${pct}%`, background: highlight ? 'var(--accent)' : undefined }} />
      </div>
    </div>
  )
}

export default function AiAnalysis({ match, pick, stake }) {
  const [state, setState] = useState({ status: 'idle', data: null, error: null })

  async function analyze() {
    if (!match) return
    setState({ status: 'loading', data: null, error: null })
    try {
      const data = await api.post('/ai/analyze-scenario', {
        partido_id: match.id,
        resultado_elegido: pick || undefined,
        stake: stake || undefined,
      })
      setState({ status: data.datos_suficientes ? 'ok' : 'insufficient', data, error: null })
    } catch (e) {
      setState({ status: 'error', data: null, error: e.message })
    }
  }

  return (
    <Card>
      <div className="row-between" style={{ marginBottom: 12 }}>
        <div>
          <p className="eyebrow">
            <Sparkles size={12} style={{ verticalAlign: -2 }} /> Análisis IA
          </p>
          <h3 style={{ fontSize: 17 }}>Estimación del modelo</h3>
        </div>
        <Button size="sm" onClick={analyze} disabled={!match || state.status === 'loading'}>
          {state.status === 'loading' ? <Loader2 size={14} className="spin" /> : <BrainCircuit size={14} />}
          {state.status === 'loading' ? 'Analizando…' : 'Analizar con IA'}
        </Button>
      </div>

      {state.status === 'idle' ? (
        <p className="muted small">
          El modelo educativo estima la probabilidad de cada resultado a partir de las variables del partido y la compara con
          la cuota publicada. Selecciona un escenario y pulsa «Analizar con IA».
        </p>
      ) : null}

      {state.status === 'loading' ? (
        <p className="muted small">
          <Loader2 size={14} className="spin" /> Procesando variables del escenario…
        </p>
      ) : null}

      {state.status === 'error' ? (
        <p className="muted small" style={{ color: 'var(--danger)' }}>
          <AlertTriangle size={13} style={{ verticalAlign: -2 }} /> {state.error}
        </p>
      ) : null}

      {state.status === 'insufficient' && state.data ? (
        <div className="sim-result">
          <p className="eyebrow">Datos insuficientes</p>
          <p className="muted small">
            {state.data.explicacion ||
              'Este escenario no tiene variables suficientes para que el modelo emita una estimación fiable. Puedes analizarlo manualmente con la lección de cuotas.'}
          </p>
        </div>
      ) : null}

      {state.status === 'ok' && state.data ? (
        <>
          <div style={{ marginBottom: 14 }}>
            <ProbBar label={`Victoria ${match.equipo_local}`} value={state.data.probabilidades?.local} highlight={pick === 'local'} />
            <ProbBar label="Empate" value={state.data.probabilidades?.empate} highlight={pick === 'empate'} />
            <ProbBar label={`Victoria ${match.equipo_visitante}`} value={state.data.probabilidades?.visitante} highlight={pick === 'visitante'} />
          </div>

          {state.data.comparativa_cuota ? (
            <div className="detail-hero" style={{ marginBottom: 12 }}>
              <p className="eyebrow">
                <Scale size={12} style={{ verticalAlign: -2 }} /> Modelo vs cuota
              </p>
              <div className="row" style={{ gap: 8, flexWrap: 'wrap', margin: '8px 0' }}>
                <Tag>Prob. implícita: {state.data.comparativa_cuota.prob_implicita != null ? `${Math.round(state.data.comparativa_cuota.prob_implicita * 100)}%` : '—'}</Tag>
                <Tag tone="lime">Prob. modelo: {state.data.comparativa_cuota.prob_modelo != null ? `${Math.round(state.data.comparativa_cuota.prob_modelo * 100)}%` : '—'}</Tag>
                <Tag>Margen: {state.data.comparativa_cuota.margen_pct != null ? `${state.data.comparativa_cuota.margen_pct}%` : '—'}</Tag>
                <Tag tone={Number(state.data.comparativa_cuota.valor_esperado_bg) >= 0 ? 'mint' : 'neutral'}>
                  EV: {state.data.comparativa_cuota.valor_esperado_bg != null ? `${state.data.comparativa_cuota.valor_esperado_bg} BG` : '—'}
                </Tag>
              </div>
              <p className="muted small">{state.data.comparativa_cuota.lectura}</p>
            </div>
          ) : null}

          {state.data.variables_influyentes?.length ? (
            <div className="detail-hero" style={{ marginBottom: 12 }}>
              <p className="eyebrow">Variables que influyen</p>
              <ul style={{ margin: '8px 0 0', paddingLeft: 18 }}>
                {state.data.variables_influyentes.slice(0, 5).map((v, i) => (
                  <li key={i} className="muted small" style={{ marginBottom: 5 }}>
                    <strong style={{ color: 'var(--text)' }}>{v.variable}</strong> — {v.lectura}
                  </li>
                ))}
              </ul>
            </div>
          ) : null}

          <p className="muted small">{state.data.explicacion}</p>
          <p className="muted small" style={{ marginTop: 8, color: 'var(--orange)' }}>
            {state.data.advertencia}
          </p>
          {state.data.modelo_version ? (
            <p className="muted small" style={{ marginTop: 6, opacity: 0.7 }}>
              Modelo {state.data.modelo_version}
            </p>
          ) : null}
        </>
      ) : null}
    </Card>
  )
}
