import { useState } from 'react'
import { Activity, Wallet, TrendingUp, TrendingDown, Info, Loader2, History, Radio, Target } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api, xpLabel } from '../api/client.js'
import { probabilityFromOdd, expectedValue, formatDate } from '../utils/format.js'
import { PageHeader, Card, Button, Tag, ProgressBar, EmptyState } from '../components/ui.jsx'
import Ventana from '../components/Ventana.jsx'
import AiAnalysis from '../components/AiAnalysis.jsx'

function LogoPair({ m, size = 34 }) {
  return (
    <span className="sim-logos">
      {m.logo_local ? <img src={m.logo_local} alt="" loading="lazy" /> : <span className="mc-logo mc-logo-fb">{(m.equipo_local || '?').charAt(0)}</span>}
      {m.logo_visit ? <img src={m.logo_visit} alt="" loading="lazy" /> : <span className="mc-logo mc-logo-fb">{(m.equipo_visitante || '?').charAt(0)}</span>}
    </span>
  )
}

export default function Simulation({ user, notify, onXp }) {
  const matches = useApi('/matches')
  const sims = useApi('/simulations')
  const [matchId, setMatchId] = useState(null)
  const [pick, setPick] = useState(null)
  const [stake, setStake] = useState(50)
  const [note, setNote] = useState('')
  const [modo, setModo] = useState('instantanea')
  const [busy, setBusy] = useState(false)
  const [last, setLast] = useState(null)
  const [historyOpen, setHistoryOpen] = useState(false)

  const all = Array.isArray(matches.data) ? matches.data : matches.data?.items || []
  const now = Date.now()
  const pool = all
    .filter((m) => {
      if (m.estado === 'finalizado' || m.estado === 'en_vivo') return false
      const d = m.fecha ? new Date(m.fecha) : null
      return !d || Number.isNaN(d.getTime()) || d.getTime() > now - 15 * 60000
    })
    .sort((a, b) => new Date(a.fecha || 0) - new Date(b.fecha || 0))

  const match = pool.find((m) => m.id === matchId) || null

  const odd = match
    ? pick === 'local'
      ? Number(match.cuota_local) || 2
      : pick === 'empate'
        ? Number(match.cuota_empate) || 2
        : pick === 'visitante'
          ? Number(match.cuota_visitante ?? match.cuota_visit) || 2
          : null
    : null
  const prob = odd ? probabilityFromOdd(odd) : 0
  const ev = odd ? expectedValue(prob, odd, stake) : 0

  async function run() {
    if (!match || !pick) return
    setBusy(true)
    try {
      const r = await api.post('/simulations', {
        partido_id: match.id,
        resultado_elegido: pick,
        stake,
        motivo: note.trim() || undefined,
        modo,
      })
      setLast(r)
      notify?.(r.resultado === 'pendiente' ? 'Simulación registrada · pendiente del resultado real' : `Simulación ${r.resultado} · ${r.delta_saldo > 0 ? '+' : ''}${r.delta_saldo} BG`)
      onXp?.()
      sims.reload()
    } catch (e) {
      notify?.(e.message)
    } finally {
      setBusy(false)
    }
  }

  function reset() {
    setLast(null)
    setPick(null)
    setNote('')
    setStake(50)
  }

  const history = Array.isArray(sims.data) ? sims.data : sims.data?.items || []

  return (
    <>
      <PageHeader
        eyebrow="Práctica con saldo virtual"
        title="Simulador virtual"
        description="Elige un partido a la izquierda y configura tu práctica en el panel derecho. Todo el flujo queda a la vista, sin saltos de página."
        action={
          <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={() => setHistoryOpen(true)}>
            <History size={14} /> Historial ({history.length})
          </Button>
        }
      />

      <div className="sim-workspace">
        {/* Selector de partidos */}
        <div>
          <div className="row-between" style={{ marginBottom: 12 }}>
            <div>
              <p className="eyebrow">1 · Elige el partido</p>
              <h3 style={{ fontSize: 17 }}>Escenarios disponibles</h3>
            </div>
            <Tag tone="mint">
              <Wallet size={11} /> {xpLabel(user.saldo_virtual)} BG
            </Tag>
          </div>
          {pool.length ? (
            <div className="sim-picker">
              {pool.slice(0, 40).map((m) => (
                <button
                  key={m.id}
                  type="button"
                  className={`sim-item ${match?.id === m.id ? 'selected' : ''}`}
                  onClick={() => {
                    setMatchId(m.id)
                    setPick(null)
                    setLast(null)
                  }}
                >
                  <LogoPair m={m} />
                  <span className="meta">
                    <strong>
                      {m.equipo_local} vs {m.equipo_visitante}
                    </strong>
                    <small>
                      {m.liga} ·{' '}
                      {m.fecha
                        ? new Date(m.fecha).toLocaleString('es-ES', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
                        : 'Por confirmar'}
                    </small>
                  </span>
                  {m.cuota_local ? (
                    <span className="chip" style={{ fontSize: 11 }}>
                      {Number(m.cuota_local).toFixed(2)} · {Number(m.cuota_empate ?? 0).toFixed(2)} · {Number(m.cuota_visitante ?? m.cuota_visit ?? 0).toFixed(2)}
                    </span>
                  ) : null}
                </button>
              ))}
            </div>
          ) : (
            <EmptyState
              title="No hay partidos próximos"
              text="Un editor debe sincronizar las ligas para cargar el calendario."
              actionLabel="Actualizar"
              onAction={() => matches.reload()}
            />
          )}
        </div>

        {/* Panel de simulación fijo */}
        <aside className="sim-panel">
          {match ? (
            <Card>
              <div className="row-between" style={{ marginBottom: 12 }}>
                <p className="eyebrow">2 · Tu escenario</p>
                <span className="chip" style={{ fontSize: 11 }}>
                  {match.liga}
                </span>
              </div>
              <div className="match-card-teams" style={{ marginBottom: 14 }}>
                <div className="mc-team">
                  {match.logo_local ? (
                    <img className="mc-logo" src={match.logo_local} alt="" />
                  ) : (
                    <span className="mc-logo mc-logo-fb">{(match.equipo_local || '?').charAt(0)}</span>
                  )}
                  <strong>{match.equipo_local}</strong>
                </div>
                <div className="mc-vs">
                  <span className="mc-vs-txt">VS</span>
                  <small>
                    {match.fecha
                      ? new Date(match.fecha).toLocaleString('es-ES', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })
                      : 'Por confirmar'}
                  </small>
                </div>
                <div className="mc-team">
                  {match.logo_visit ? (
                    <img className="mc-logo" src={match.logo_visit} alt="" />
                  ) : (
                    <span className="mc-logo mc-logo-fb">{(match.equipo_visitante || '?').charAt(0)}</span>
                  )}
                  <strong>{match.equipo_visitante}</strong>
                </div>
              </div>

              <div className="sim-pick" style={{ marginBottom: 12 }}>
                {[
                  ['local', `Victoria ${match.equipo_local}`, match.cuota_local],
                  ['empate', 'Empate', match.cuota_empate],
                  ['visitante', `Victoria ${match.equipo_visitante}`, match.cuota_visitante ?? match.cuota_visit],
                ].map(([id, label, rawOdd]) => {
                  const oddVal = rawOdd ? Number(rawOdd) : 2
                  return (
                    <button key={id} type="button" className={pick === id ? 'selected' : ''} onClick={() => setPick(id)}>
                      {label}
                      <div style={{ marginTop: 6, color: 'var(--accent)', fontWeight: 800 }}>{oddVal.toFixed(2)}</div>
                      <div className="muted small">{rawOdd ? `${probabilityFromOdd(oddVal)}% implícita` : 'cuota estimada'}</div>
                    </button>
                  )
                })}
              </div>

              <div className="field" style={{ marginBottom: 12 }}>
                <label htmlFor="stake">Stake virtual: {stake} BG</label>
                <input
                  id="stake"
                  className="sim-range"
                  type="range"
                  min={10}
                  max={Math.min(500, Math.max(10, Math.floor(user.saldo_virtual)))}
                  step={10}
                  value={Math.min(stake, Math.max(10, Math.floor(user.saldo_virtual)))}
                  onChange={(e) => setStake(Number(e.target.value))}
                />
              </div>

              <div className="field" style={{ marginBottom: 12 }}>
                <label htmlFor="note">Motivo del análisis</label>
                <input id="note" value={note} onChange={(e) => setNote(e.target.value)} placeholder="Ej: mejor forma reciente y localía" maxLength={160} />
              </div>

              <div className="field" style={{ marginBottom: 14 }}>
                <label>Modalidad</label>
                <div className="sim-pick" style={{ gridTemplateColumns: '1fr 1fr' }}>
                  <button type="button" className={modo === 'instantanea' ? 'selected' : ''} onClick={() => setModo('instantanea')}>
                    Instantánea
                    <div className="muted small" style={{ marginTop: 4 }}>
                      Se liquida ahora.
                    </div>
                  </button>
                  <button type="button" className={modo === 'seguimiento' ? 'selected' : ''} onClick={() => setModo('seguimiento')}>
                    Seguimiento
                    <div className="muted small" style={{ marginTop: 4 }}>
                      Con el resultado real.
                    </div>
                  </button>
                </div>
              </div>

              <div className="row-between" style={{ marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
                <div className="row" style={{ gap: 8 }}>
                  <Tag>Prob. {prob}%</Tag>
                  <Tag tone={ev >= 0 ? 'mint' : 'neutral'}>
                    EV {ev > 0 ? '+' : ''}
                    {ev} BG
                  </Tag>
                </div>
              </div>
              <Button block onClick={run} disabled={!pick || busy}>
                {busy ? <Loader2 size={15} className="spin" /> : <Activity size={15} />} Ejecutar simulación
              </Button>

              {last ? (
                <div className={`sim-result ${last.resultado === 'ganada' ? 'win' : last.resultado === 'perdida' ? 'loss' : ''}`} style={{ marginTop: 12 }}>
                  <div className="row-between" style={{ flexWrap: 'wrap', gap: 8 }}>
                    <div>
                      <p className="eyebrow">
                        {last.resultado === 'pendiente' ? 'Pendiente del resultado real' : last.resultado === 'ganada' ? 'Escenario favorable' : 'Escenario desfavorable'}
                      </p>
                      <h3 style={{ fontSize: 19 }}>
                        {last.resultado === 'pendiente' ? 'En seguimiento' : `${last.delta_saldo > 0 ? '+' : ''}${last.delta_saldo} BG`}
                      </h3>
                    </div>
                    {last.resultado === 'ganada' ? <TrendingUp size={24} color="var(--mint)" /> : last.resultado === 'perdida' ? <TrendingDown size={24} color="var(--danger)" /> : <Radio size={24} color="var(--accent)" />}
                  </div>
                  <p className="muted small" style={{ marginTop: 8 }}>
                    +20 XP por registrar la práctica. El objetivo es entrenar tu criterio y revisar tus decisiones.
                  </p>
                  <Button variant="secondary" size="sm" style={{ marginTop: 10 }} onClick={reset}>
                    Nueva simulación
                  </Button>
                </div>
              ) : null}
            </Card>
          ) : (
            <Card>
              <div className="empty">
                <Target size={26} color="var(--accent)" style={{ marginBottom: 8 }} />
                <h4>Selecciona un partido</h4>
                <p className="small">Elige un escenario de la lista para configurar aquí tu práctica con saldo virtual.</p>
              </div>
            </Card>
          )}

          <AiAnalysis match={match} pick={pick} stake={stake} />

          <Card>
            <div className="row" style={{ alignItems: 'flex-start', gap: 10 }}>
              <Info size={17} color="var(--accent)" style={{ marginTop: 2 }} />
              <div>
                <p className="eyebrow">Gestión de banca</p>
                <div className="row-between" style={{ margin: '8px 0 6px' }}>
                  <span className="muted small">Exposición actual</span>
                  <strong>{Math.round((stake / Math.max(user.saldo_virtual, 1)) * 100)}%</strong>
                </div>
                <ProgressBar value={(stake / Math.max(user.saldo_virtual, 1)) * 100} thin />
                <p className="muted small" style={{ marginTop: 8 }}>
                  El saldo BG es únicamente virtual. Recomendación: mantén cada práctica por debajo del 5% de tu saldo.
                </p>
              </div>
            </div>
          </Card>
        </aside>
      </div>

      <Ventana open={historyOpen} onClose={() => setHistoryOpen(false)} eyebrow="Registro" title="Historial de simulaciones" subtitle="Todas tus prácticas con saldo virtual" size="lg">
        {history.length ? (
          <table className="table">
            <thead>
              <tr>
                <th>Fecha</th>
                <th>Partido</th>
                <th>Elección</th>
                <th>Stake</th>
                <th>Resultado</th>
                <th>Delta</th>
              </tr>
            </thead>
            <tbody>
              {history.map((s) => (
                <tr key={s.id}>
                  <td>{formatDate(s.fecha)}</td>
                  <td>{s.equipo_local ? `${s.equipo_local} vs ${s.equipo_visitante ?? s.equipo_visit}` : '—'}</td>
                  <td>{s.resultado_elegido}</td>
                  <td>{s.stake} BG</td>
                  <td>
                    <Tag tone={s.resultado === 'ganada' ? 'mint' : s.resultado === 'perdida' ? 'neutral' : 'lime'}>{s.resultado}</Tag>
                  </td>
                  <td style={{ color: (s.delta_saldo || 0) >= 0 ? 'var(--mint)' : 'var(--danger)' }}>
                    {s.resultado === 'pendiente' ? '—' : `${s.delta_saldo > 0 ? '+' : ''}${s.delta_saldo} BG`}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <EmptyState title="Sin registros" text="Tus simulaciones aparecerán aquí." />
        )}
      </Ventana>
    </>
  )
}
