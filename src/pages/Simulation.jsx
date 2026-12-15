import { useState } from 'react'
import { Activity, Wallet, TrendingUp, TrendingDown, Info, Loader2, History, Radio } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api, xpLabel } from '../api/client.js'
import { probabilityFromOdd, expectedValue, formatDate } from '../utils/format.js'
import { PageHeader, Card, Button, Tag, ProgressBar, EmptyState } from '../components/ui.jsx'
import Ventana from '../components/Ventana.jsx'
import AiAnalysis from '../components/AiAnalysis.jsx'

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
  // Solo partidos próximos: excluye finalizados, en vivo y programados caducados.
  const now = Date.now()
  const pool = all.filter((m) => {
    if (m.estado === 'finalizado' || m.estado === 'en_vivo') return false
    const d = m.fecha ? new Date(m.fecha) : null
    return !d || Number.isNaN(d.getTime()) || d.getTime() > now - 15 * 60000
  })
  const match = pool.find((m) => m.id === matchId) || pool[0] || null

  const odd = match
    ? pick === 'local'
      ? Number(match.cuota_local) || 2
      : pick === 'empate'
        ? Number(match.cuota_empate) || 2
        : pick === 'visitante'
          ? Number(match.cuota_visit) || 2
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
        description="Aplica tu análisis con saldo BG. Puedes practicar con liquidación instantánea o vincular la práctica al resultado real de un partido."
        action={
          <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={() => setHistoryOpen(true)}>
            <History size={14} /> Historial ({history.length})
          </Button>
        }
      />

      <div className="home-grid">
        <div className="stack" style={{ gap: 20 }}>
          <Card>
            <div className="row-between" style={{ marginBottom: 16 }}>
              <div>
                <p className="eyebrow">1 · Elige el partido</p>
                <h3 style={{ fontSize: 17 }}>Escenario deportivo</h3>
              </div>
              <Tag tone="mint">
                <Wallet size={11} /> {xpLabel(user.saldo_virtual)} BG disponibles
              </Tag>
            </div>
            {pool.length ? (
              <div className="stack" style={{ gap: 9 }}>
                {pool.slice(0, 8).map((m) => (
                  <button
                    key={m.id}
                    type="button"
                    className="lesson-row"
                    style={match?.id === m.id ? { borderColor: 'var(--accent)', background: 'rgba(91,156,255,0.08)' } : undefined}
                    onClick={() => {
                      setMatchId(m.id)
                      setPick(null)
                      setLast(null)
                    }}
                  >
                    <span className="meta">
                      <strong>
                        {m.equipo_local} vs {m.equipo_visit}
                      </strong>
                      <small>
                        {m.liga} · Local {Number(m.cuota_local).toFixed(2)} · Empate {Number(m.cuota_empate || 0).toFixed(2)} · Visitante{' '}
                        {Number(m.cuota_visit || 0).toFixed(2)}
                      </small>
                    </span>
                    {m.estado === 'en_vivo' ? <Tag tone="mint">EN VIVO</Tag> : null}
                  </button>
                ))}
              </div>
            ) : (
              <EmptyState
                title="No hay partidos con cuotas"
                text="Un editor debe sincronizar las ligas para cargar partidos con cuotas reales."
                actionLabel="Actualizar"
                onAction={() => matches.reload()}
              />
            )}
          </Card>

          <Card>
            <p className="eyebrow">2 · Elige tu resultado</p>
            <h3 style={{ fontSize: 17, marginBottom: 14 }}>¿Qué resultado analizas?</h3>
            {match ? (
              <div className="sim-pick">
                {[
                  ['local', `Victoria ${match.equipo_local}`, match.cuota_local],
                  ['empate', 'Empate', match.cuota_empate],
                  ['visitante', `Victoria ${match.equipo_visit}`, match.cuota_visit],
                ].map(([id, label, rawOdd]) => {
                  const odd = rawOdd ? Number(rawOdd) : 2
                  return (
                    <button key={id} type="button" className={pick === id ? 'selected' : ''} onClick={() => setPick(id)}>
                      {label}
                      <div style={{ marginTop: 6, color: 'var(--accent)', fontWeight: 800 }}>{odd.toFixed(2)}</div>
                      <div className="muted small">
                        {rawOdd ? `${probabilityFromOdd(odd)}% implícita` : 'cuota estimada'}
                      </div>
                    </button>
                  )
                })}
              </div>
            ) : (
              <p className="muted small">Selecciona primero un partido con cuotas publicadas.</p>
            )}
          </Card>

          <Card>
            <p className="eyebrow">3 · Define tu práctica</p>
            <div className="field" style={{ marginTop: 10 }}>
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
            <div className="field" style={{ marginTop: 14 }}>
              <label htmlFor="note">Motivo del análisis</label>
              <input id="note" value={note} onChange={(e) => setNote(e.target.value)} placeholder="Ej: mejor forma reciente y localía" maxLength={160} />
            </div>
            <div className="field" style={{ marginTop: 14 }}>
              <label>Modalidad</label>
              <div className="sim-pick" style={{ gridTemplateColumns: '1fr 1fr' }}>
                <button type="button" className={modo === 'instantanea' ? 'selected' : ''} onClick={() => setModo('instantanea')}>
                  Práctica instantánea
                  <div className="muted small" style={{ marginTop: 4 }}>
                    Se liquida ahora según el modelo de probabilidad.
                  </div>
                </button>
                <button type="button" className={modo === 'seguimiento' ? 'selected' : ''} onClick={() => setModo('seguimiento')}>
                  Seguimiento real
                  <div className="muted small" style={{ marginTop: 4 }}>
                    Se liquida con el resultado real del partido.
                  </div>
                </button>
              </div>
            </div>
            <div className="row-between" style={{ marginTop: 16, flexWrap: 'wrap', gap: 10 }}>
              <div className="row" style={{ gap: 8 }}>
                <Tag>Prob. implícita {prob}%</Tag>
                <Tag tone={ev >= 0 ? 'mint' : 'neutral'}>
                  EV {ev > 0 ? '+' : ''}
                  {ev} BG
                </Tag>
              </div>
              <Button onClick={run} disabled={!pick || busy || !match}>
                {busy ? <Loader2 size={15} className="spin" /> : <Activity size={15} />} Ejecutar simulación
              </Button>
            </div>
          </Card>

          <AiAnalysis match={match} pick={pick} stake={stake} />

          {last ? (
            <div className={`sim-result ${last.resultado === 'ganada' ? 'win' : last.resultado === 'perdida' ? 'loss' : ''}`}>
              <div className="row-between" style={{ flexWrap: 'wrap', gap: 10 }}>
                <div>
                  <p className="eyebrow">
                    {last.resultado === 'pendiente'
                      ? 'Pendiente del resultado real'
                      : last.resultado === 'ganada'
                        ? 'Escenario favorable'
                        : 'Escenario desfavorable'}
                  </p>
                  <h3 style={{ fontSize: 20 }}>
                    {last.resultado === 'pendiente' ? 'En seguimiento' : `${last.delta_saldo > 0 ? '+' : ''}${last.delta_saldo} BG`}
                  </h3>
                  <p className="muted small" style={{ marginTop: 6 }}>
                    Cuota {Number(last.cuota).toFixed(2)} · stake {last.stake} BG · {last.modo === 'seguimiento' ? 'liquidación con resultado real' : 'liquidación instantánea'}
                  </p>
                </div>
                {last.resultado === 'ganada' ? <TrendingUp size={28} color="var(--mint)" /> : last.resultado === 'perdida' ? <TrendingDown size={28} color="var(--danger)" /> : <Radio size={28} color="var(--accent)" />}
              </div>
              <p className="muted small" style={{ marginTop: 12 }}>
                +20 XP por registrar la práctica. El objetivo es entrenar tu criterio y revisar tus decisiones.
              </p>
              <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={reset}>
                Nueva simulación
              </Button>
            </div>
          ) : null}
        </div>

        <div className="stack" style={{ gap: 20 }}>
          <Card>
            <p className="eyebrow">Historial reciente</p>
            <h3 style={{ fontSize: 17, marginBottom: 12 }}>Tus últimas prácticas</h3>
            {history.length ? (
              history.slice(0, 6).map((s) => (
                <div key={s.id} className="upcoming-item">
                  <span className="when">{formatDate(s.fecha)}</span>
                  <span className="teams" style={{ fontSize: 12 }}>
                    {s.equipo_local ? `${s.equipo_local} vs ${s.equipo_visit}` : 'Simulación'}
                    <div className="muted small">
                      {s.resultado_elegido} · {s.stake} BG {s.resultado === 'pendiente' ? '· pendiente' : ''}
                    </div>
                  </span>
                  <span className="odd" style={{ color: (s.delta_saldo || 0) >= 0 ? 'var(--mint)' : 'var(--danger)' }}>
                    {s.resultado === 'pendiente' ? '—' : `${s.delta_saldo > 0 ? '+' : ''}${s.delta_saldo} BG`}
                  </span>
                </div>
              ))
            ) : (
              <EmptyState title="Aún sin prácticas" text="Ejecuta tu primera simulación para verla aquí." />
            )}
          </Card>

          <Card>
            <div className="row" style={{ alignItems: 'flex-start', gap: 10 }}>
              <Info size={17} color="var(--accent)" style={{ marginTop: 2 }} />
              <div>
                <p className="eyebrow">Recordatorio educativo</p>
                <p className="muted small">
                  El saldo BG es únicamente virtual: no se deposita ni se retira. Tu métrica de éxito es la calidad del proceso
                  de decisión, no el saldo final.
                </p>
              </div>
            </div>
          </Card>

          <Card>
            <p className="eyebrow">Gestión de banca</p>
            <div className="row-between" style={{ margin: '10px 0 8px' }}>
              <span className="muted small">Exposición actual</span>
              <strong>{Math.round((stake / Math.max(user.saldo_virtual, 1)) * 100)}%</strong>
            </div>
            <ProgressBar value={(stake / Math.max(user.saldo_virtual, 1)) * 100} thin />
            <p className="muted small" style={{ marginTop: 10 }}>
              Recomendación: mantén cada práctica por debajo del 5% de tu saldo virtual.
            </p>
          </Card>
        </div>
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
                  <td>{s.equipo_local ? `${s.equipo_local} vs ${s.equipo_visit}` : '—'}</td>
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
