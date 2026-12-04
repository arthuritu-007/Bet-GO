import { useMemo, useState } from 'react'
import { Activity, Wallet, TrendingUp, TrendingDown, Info } from 'lucide-react'
import { featuredMatch, liveMatches, upcomingMatches } from '../data/sports.js'
import { PageHeader, Card, Button, Tag, ProgressBar, SectionHeader, EmptyState } from '../components/ui.jsx'
import { probabilityFromOdd, expectedValue, formatNumber, formatDate } from '../utils/format.js'

const pool = [
  {
    id: 'sim-fx',
    label: `${featuredMatch.home.name} vs ${featuredMatch.away.name}`,
    league: featuredMatch.league,
    odds: featuredMatch.odds,
    options: [
      { id: 'home', label: `Victoria ${featuredMatch.home.code}` },
      { id: 'draw', label: 'Empate' },
      { id: 'away', label: `Victoria ${featuredMatch.away.code}` },
    ],
  },
  ...liveMatches.map((m) => ({
    id: m.id,
    label: `${m.home} vs ${m.away}`,
    league: m.league,
    odds: m.odds,
    options: [
      { id: 'home', label: `Victoria ${m.home}` },
      { id: 'draw', label: 'Empate' },
      { id: 'away', label: `Victoria ${m.away}` },
    ],
  })),
  ...upcomingMatches.slice(0, 2).map((m) => ({
    id: m.id,
    label: `${m.home} vs ${m.away}`,
    league: m.league,
    odds: m.odds,
    options: [
      { id: 'home', label: `Victoria ${m.home}` },
      { id: 'draw', label: 'Empate' },
      { id: 'away', label: `Victoria ${m.away}` },
    ],
  })),
]

export default function Simulation({ state, onRunSimulation }) {
  const [matchId, setMatchId] = useState(pool[0].id)
  const [pick, setPick] = useState(null)
  const [stake, setStake] = useState(50)
  const [note, setNote] = useState('')
  const [result, setResult] = useState(null)

  const match = pool.find((m) => m.id === matchId) || pool[0]

  const odd = pick === 'home' ? match.odds.home : pick === 'draw' ? match.odds.draw : pick === 'away' ? match.odds.away : null
  const prob = odd ? probabilityFromOdd(odd) : 0
  const ev = odd ? expectedValue(prob, odd, stake) : 0

  function run() {
    if (!pick || !odd) return
    // Resultado didáctico determinista: depende del EV y del tamaño del stake para hacer visible el proceso.
    const roll = ((match.id.length * 7 + stake + pick.length * 13) % 100) / 100
    const win = roll < prob / 100
    const delta = win ? Math.round(stake * (odd - 1)) : -stake
    const entry = {
      match: match.label,
      pick: match.options.find((o) => o.id === pick)?.label || pick,
      odd,
      prob,
      stake,
      note: note.trim(),
      result: win ? 'win' : 'loss',
      delta,
      ev: ev,
    }
    onRunSimulation(entry)
    setResult(entry)
  }

  function reset() {
    setResult(null)
    setPick(null)
    setNote('')
    setStake(50)
  }

  return (
    <>
      <PageHeader
        eyebrow="Práctica con saldo virtual"
        title="Simulador virtual"
        description="Aplica lo aprendido en escenarios con saldo BG. No hay dinero real: el objetivo es entrenar tu criterio y registrar tus decisiones."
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
                <Wallet size={11} /> {formatNumber(state.balance)} BG disponibles
              </Tag>
            </div>
            <div className="stack" style={{ gap: 9 }}>
              {pool.map((m) => (
                <button
                  key={m.id}
                  type="button"
                  className={`lesson-row ${matchId === m.id ? '' : ''}`}
                  style={matchId === m.id ? { borderColor: 'var(--accent)', background: 'rgba(200,241,105,0.07)' } : undefined}
                  onClick={() => {
                    setMatchId(m.id)
                    setPick(null)
                    setResult(null)
                  }}
                >
                  <span className="meta">
                    <strong>{m.label}</strong>
                    <small>
                      {m.league} · Local {m.odds.home.toFixed(2)} · Empate {m.odds.draw.toFixed(2)} · Visitante{' '}
                      {m.odds.away.toFixed(2)}
                    </small>
                  </span>
                </button>
              ))}
            </div>
          </Card>

          <Card>
            <p className="eyebrow">2 · Elige tu resultado</p>
            <h3 style={{ fontSize: 17, marginBottom: 14 }}>¿Qué resultado analizas?</h3>
            <div className="sim-pick">
              {match.options.map((o) => {
                const odd = o.id === 'home' ? match.odds.home : o.id === 'draw' ? match.odds.draw : match.odds.away
                return (
                  <button key={o.id} type="button" className={pick === o.id ? 'selected' : ''} onClick={() => setPick(o.id)}>
                    {o.label}
                    <div style={{ marginTop: 6, color: 'var(--accent)', fontWeight: 800 }}>{odd.toFixed(2)}</div>
                    <div className="muted small">{probabilityFromOdd(odd)}% implícita</div>
                  </button>
                )
              })}
            </div>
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
                max={Math.min(500, Math.max(10, state.balance))}
                step={10}
                value={Math.min(stake, Math.max(10, state.balance))}
                onChange={(e) => setStake(Number(e.target.value))}
              />
            </div>
            <div className="field" style={{ marginTop: 14 }}>
              <label htmlFor="note">Motivo del análisis (opcional)</label>
              <input
                id="note"
                value={note}
                onChange={(e) => setNote(e.target.value)}
                placeholder="Ej: mejor forma reciente y localía"
              />
            </div>
            <div className="row-between" style={{ marginTop: 16, flexWrap: 'wrap', gap: 10 }}>
              <div className="row" style={{ gap: 8 }}>
                <Tag>Prob. implícita {prob}%</Tag>
                <Tag tone={ev >= 0 ? 'mint' : 'neutral'}>EV {ev > 0 ? '+' : ''}{ev} BG</Tag>
              </div>
              <Button onClick={run} disabled={!pick}>
                <Activity size={15} /> Ejecutar simulación
              </Button>
            </div>
          </Card>

          {result ? (
            <div className={`sim-result ${result.result}`}>
              <div className="row-between" style={{ flexWrap: 'wrap', gap: 10 }}>
                <div>
                  <p className="eyebrow">{result.result === 'win' ? 'Escenario favorable' : 'Escenario desfavorable'}</p>
                  <h3 style={{ fontSize: 20 }}>
                    {result.result === 'win' ? '+' : ''}
                    {result.delta} BG
                  </h3>
                  <p className="muted small" style={{ marginTop: 6 }}>
                    {result.match} · {result.pick} · cuota {result.odd.toFixed(2)} · stake {result.stake} BG
                  </p>
                </div>
                {result.result === 'win' ? <TrendingUp size={28} color="var(--mint)" /> : <TrendingDown size={28} color="var(--danger)" />}
              </div>
              <p className="muted small" style={{ marginTop: 12 }}>
                +20 XP por ejecutar la simulación. Registra siempre el motivo: aprender de aciertos y errores es el objetivo.
              </p>
              <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={reset}>
                Nueva simulación
              </Button>
            </div>
          ) : null}
        </div>

        <div className="stack" style={{ gap: 20 }}>
          <Card>
            <p className="eyebrow">Historial</p>
            <h3 style={{ fontSize: 17, marginBottom: 12 }}>Tus últimas prácticas</h3>
            {state.simulationHistory.length ? (
              state.simulationHistory.slice(0, 8).map((s) => (
                <div key={s.id} className="upcoming-item">
                  <span className="when">{formatDate(s.date)}</span>
                  <span className="teams" style={{ fontSize: 12 }}>
                    {s.match}
                    <div className="muted small">
                      {s.pick} · {s.stake} BG
                    </div>
                  </span>
                  <span className="odd" style={{ color: s.delta >= 0 ? 'var(--mint)' : 'var(--danger)' }}>
                    {s.delta > 0 ? '+' : ''}
                    {s.delta} BG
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
                <p className="eyebrow">Recordatorio didáctico</p>
                <p className="muted small">
                  La varianza existe incluso con buenas decisiones. El saldo BG no se convierte en dinero real y las cuotas
                  son datos de demostración. Tu métrica de éxito es la calidad del proceso, no el saldo final.
                </p>
              </div>
            </div>
          </Card>

          <Card>
            <p className="eyebrow">Gestión de banca</p>
            <div className="row-between" style={{ margin: '10px 0 8px' }}>
              <span className="muted small">Exposición actual</span>
              <strong>{Math.round((stake / Math.max(state.balance, 1)) * 100)}%</strong>
            </div>
            <ProgressBar value={(stake / Math.max(state.balance, 1)) * 100} thin />
            <p className="muted small" style={{ marginTop: 10 }}>
              Recomendación educativa: mantén cada práctica por debajo del 5% de tu saldo virtual.
            </p>
          </Card>
        </div>
      </div>
    </>
  )
}
