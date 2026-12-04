import { useMemo } from 'react'
import { Trophy, Flame, Loader2 } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { xpLabel } from '../api/client.js'
import { levelFromXp } from '../data/levels.js'
import { PageHeader, Card, Tag, StatCard, EmptyState } from '../components/ui.jsx'
import { initialsOf } from '../utils/format.js'

export default function Ranking({ user }) {
  const data = useApi('/ranking')
  const board = Array.isArray(data.data) ? data.data : data.data?.items || []
  const myPos = useMemo(() => {
    const idx = board.findIndex((r) => r.es_yo)
    return idx >= 0 ? idx + 1 : null
  }, [board])
  const lvl = levelFromXp(user.xp)

  return (
    <>
      <PageHeader
        eyebrow="Gamificación"
        title="Ranking de la comunidad"
        description="Posiciones por XP acumulado. Competir motiva, pero tu verdadero rival es tu criterio de ayer."
      />

      <div className="grid-3" style={{ marginBottom: 24 }}>
        <StatCard label="Tu posición" value={myPos ? `#${myPos}` : '—'} hint={`de ${board.length} participantes`} icon={Trophy} />
        <StatCard label="Tus XP" value={xpLabel(user.xp)} hint={`Nivel ${lvl.level}`} />
        <StatCard label="Racha" value={`${user.racha_dias} d`} hint="Días consecutivos practicando" icon={Flame} />
      </div>

      {data.loading ? (
        <Card>
          <span className="muted small">
            <Loader2 size={14} className="spin" /> Cargando ranking…
          </span>
        </Card>
      ) : board.length ? (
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
                <tr key={r.id} className={r.es_yo ? 'rank-me' : ''}>
                  <td>
                    <span className={`rank-pos ${i < 3 ? 'top' : ''}`}>{i + 1}</span>
                  </td>
                  <td>
                    <div className="row" style={{ gap: 10 }}>
                      <span className="avatar-xs">{initialsOf(r.nombre)}</span>
                      <strong>{r.nombre}</strong>
                      {r.es_yo ? <Tag tone="lime">Tú</Tag> : null}
                    </div>
                  </td>
                  <td>Nivel {r.nivel}</td>
                  <td style={{ color: 'var(--accent)', fontWeight: 700 }}>{xpLabel(r.xp)}</td>
                  <td>
                    <span className="row" style={{ gap: 6 }}>
                      <Flame size={13} color="var(--orange)" /> {r.racha_dias}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      ) : (
        <EmptyState title="Ranking vacío" text="Las posiciones se calculan con el XP de todos los usuarios registrados." />
      )}

      <Card style={{ marginTop: 18 }}>
        <p className="muted small">
          El ranking se calcula en el servidor con el XP real de cada cuenta. La plataforma es educativa: no hay premios en
          dinero y el saldo virtual BG carece de valor monetario.
        </p>
      </Card>
    </>
  )
}
