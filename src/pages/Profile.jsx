import { Flame, Star, Wallet, BookOpen, Activity, Trophy } from 'lucide-react'
import { levelFromXp, LEVELS } from '../data/levels.js'
import { PageHeader, Card, StatCard, ProgressBar, Tag, Button } from '../components/ui.jsx'
import { formatNumber, initialsOf, formatDate } from '../utils/format.js'

export default function Profile({ state, onNavigate, onLogout }) {
  const lvl = levelFromXp(state.xp)
  const name = state.session.name || 'Estudiante'

  return (
    <>
      <PageHeader eyebrow="Cuenta" title="Mi perfil" description="Tu progreso, estadísticas y actividad reciente en BetGO." />

      <Card className="card-lg" style={{ marginBottom: 20 }}>
        <div className="profile-hero" style={{ flexWrap: 'wrap' }}>
          <div className="profile-avatar">{initialsOf(name)}</div>
          <div style={{ flex: 1, minWidth: 200 }}>
            <h2 style={{ fontSize: 24 }}>{name}</h2>
            <p className="muted small">{state.session.email}</p>
            <div className="row" style={{ marginTop: 10, flexWrap: 'wrap', gap: 8 }}>
              <Tag tone="lime">Nivel {lvl.level}</Tag>
              <Tag>{lvl.title}</Tag>
              <Tag tone="mint">Racha {state.streak} días</Tag>
            </div>
          </div>
          <div style={{ minWidth: 220 }}>
            <div className="row-between" style={{ marginBottom: 8 }}>
              <span className="muted small">
                {formatNumber(state.xp)} / {lvl.nextXp ? formatNumber(lvl.nextXp) : formatNumber(lvl.xp)} XP
              </span>
              <span className="muted small">{lvl.progress}%</span>
            </div>
            <ProgressBar value={lvl.progress} />
            <p className="muted small" style={{ marginTop: 8 }}>
              {lvl.isMax ? 'Nivel máximo alcanzado' : `${formatNumber(lvl.xpToNext)} XP para el nivel ${lvl.level + 1}`}
            </p>
          </div>
        </div>
      </Card>

      <div className="grid-4" style={{ marginBottom: 20 }}>
        <StatCard label="XP total" value={formatNumber(state.xp)} icon={Star} />
        <StatCard label="Racha" value={`${state.streak} d`} icon={Flame} />
        <StatCard label="Saldo virtual" value={`${formatNumber(state.balance)} BG`} icon={Wallet} hint="Sin valor monetario" />
        <StatCard label="Lecciones" value={state.completedLessons.length} icon={BookOpen} />
      </div>

      <div className="home-grid">
        <div className="stack">
          <Card>
            <p className="eyebrow">Historial de simulaciones</p>
            <h3 style={{ fontSize: 17, margin: '6px 0 12px' }}>Prácticas recientes</h3>
            {state.simulationHistory.length ? (
              state.simulationHistory.slice(0, 6).map((s) => (
                <div key={s.id} className="upcoming-item">
                  <span className="when">{formatDate(s.date)}</span>
                  <span className="teams" style={{ fontSize: 12.5 }}>
                    {s.match}
                    <div className="muted small">{s.pick}</div>
                  </span>
                  <span className="odd" style={{ color: s.delta >= 0 ? 'var(--mint)' : 'var(--danger)' }}>
                    {s.delta > 0 ? '+' : ''}
                    {s.delta} BG
                  </span>
                </div>
              ))
            ) : (
              <p className="muted small">Aún no has registrado simulaciones.</p>
            )}
            <Button variant="secondary" size="sm" style={{ marginTop: 14 }} onClick={() => onNavigate('simulation')}>
              <Activity size={14} /> Ir al simulador
            </Button>
          </Card>
        </div>

        <div className="stack">
          <Card>
            <p className="eyebrow">Niveles por XP</p>
            <h3 style={{ fontSize: 17, margin: '6px 0 12px' }}>Tu escala de progreso</h3>
            {LEVELS.map((l) => {
              const reached = state.xp >= l.xp
              return (
                <div key={l.level} className="upcoming-item">
                  <span className="when" style={{ color: reached ? 'var(--accent)' : 'var(--muted-2)', fontWeight: 700 }}>
                    Nivel {l.level}
                  </span>
                  <span className="teams" style={{ fontSize: 12.5 }}>
                    {l.title}
                  </span>
                  <span className="odd" style={{ color: reached ? 'var(--text)' : 'var(--muted-2)' }}>
                    {formatNumber(l.xp)} XP
                  </span>
                </div>
              )
            })}
          </Card>

          <Card>
            <p className="eyebrow">Actividad</p>
            <div className="row" style={{ gap: 10, marginTop: 10, flexWrap: 'wrap' }}>
              <Tag tone="mint">
                <Trophy size={11} /> {state.achievements.length} logros
              </Tag>
              <Tag>{state.claimedMissions.length} misiones reclamadas</Tag>
              <Tag>{state.fantasyLineups.length} plantillas fantasy</Tag>
            </div>
            <Button variant="ghost" size="sm" style={{ marginTop: 16 }} onClick={onLogout}>
              Cerrar sesión
            </Button>
          </Card>
        </div>
      </div>
    </>
  )
}
