import { useMemo } from 'react'
import { Trophy, Flame } from 'lucide-react'
import { rankingBoard } from '../data/gamification.js'
import { levelFromXp } from '../data/levels.js'
import { PageHeader, Card, Tag, StatCard } from '../components/ui.jsx'
import { formatNumber, initialsOf } from '../utils/format.js'

export default function Ranking({ state }) {
  const me = useMemo(() => {
    const lvl = levelFromXp(state.xp)
    return {
      id: 'me',
      name: state.session.name || 'Tú',
      level: lvl.level,
      xp: state.xp,
      streak: state.streak,
      me: true,
    }
  }, [state])

  const board = useMemo(() => {
    const list = [...rankingBoard, me].sort((a, b) => b.xp - a.xp)
    return list
  }, [me])

  const myPos = board.findIndex((r) => r.me) + 1

  return (
    <>
      <PageHeader
        eyebrow="Gamificación"
        title="Ranking de la comunidad"
        description="Posiciones basadas en XP acumulado. Competir motiva, pero tu verdadero rival es tu criterio de ayer."
      />

      <div className="grid-3" style={{ marginBottom: 24 }}>
        <StatCard label="Tu posición" value={`#${myPos}`} hint={`de ${board.length} participantes`} icon={Trophy} />
        <StatCard label="Tus XP" value={formatNumber(state.xp)} hint={`Nivel ${levelFromXp(state.xp).level}`} />
        <StatCard label="Racha" value={`${state.streak} d`} hint="Días consecutivos practicando" icon={Flame} />
      </div>

      <Card className="card-lg">
        <table className="table">
          <thead>
            <tr>
              <th>#</th>
              <th>Participante</th>
              <th>Nivel</th>
              <th>XP</th>
              <th>Racha</th>
            </tr>
          </thead>
          <tbody>
            {board.map((r, i) => (
              <tr key={r.id} className={r.me ? 'rank-me' : ''}>
                <td>
                  <span className={`rank-pos ${i < 3 ? 'top' : ''}`}>{i + 1}</span>
                </td>
                <td>
                  <div className="row" style={{ gap: 10 }}>
                    <span className="avatar-xs">{initialsOf(r.name)}</span>
                    <strong>{r.name}</strong>
                    {r.me ? <Tag tone="lime">Tú</Tag> : null}
                  </div>
                </td>
                <td>Nivel {r.level}</td>
                <td style={{ color: 'var(--accent)', fontWeight: 700 }}>{formatNumber(r.xp)}</td>
                <td>
                  <span className="row" style={{ gap: 6 }}>
                    <Flame size={13} color="var(--orange)" /> {r.streak}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <Card style={{ marginTop: 18 }}>
        <p className="muted small">
          El ranking es una demostración con datos locales. En producción se calcularía con la base de datos del sistema y
          políticas anti-trampa (límite de XP diario, validación de cuestionarios).
        </p>
      </Card>
    </>
  )
}
