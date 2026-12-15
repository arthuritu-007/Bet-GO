import { Flame, Star, Wallet, BookOpen, Activity, Trophy, Loader2 } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api, xpLabel } from '../api/client.js'
import { levelFromXp, LEVELS } from '../data/levels.js'
import { PageHeader, Card, StatCard, ProgressBar, Tag, Button, EmptyState } from '../components/ui.jsx'
import { initialsOf, formatDate } from '../utils/format.js'
import Recommendations from '../components/Recommendations.jsx'

export default function Profile({ user, onNavigate, onLogout }) {
  const progress = useApi('/progress')
  const sims = useApi('/simulations')
  const lvl = levelFromXp(user.xp)
  const history = Array.isArray(sims.data) ? sims.data : sims.data?.items || []
  const done = progress.data?.completedLessons || []

  return (
    <>
      <PageHeader eyebrow="Cuenta" title="Mi perfil" description="Tu progreso, estadísticas y actividad reciente en BetGO." />

      <Card className="card-lg" style={{ marginBottom: 20 }}>
        <div className="profile-hero" style={{ flexWrap: 'wrap' }}>
          <div className="profile-avatar">{initialsOf(user.nombre)}</div>
          <div style={{ flex: 1, minWidth: 200 }}>
            <h2 style={{ fontSize: 24 }}>{user.nombre}</h2>
            <p className="muted small">{user.email}</p>
            <div className="row" style={{ marginTop: 10, flexWrap: 'wrap', gap: 8 }}>
              <Tag tone="lime">Nivel {lvl.level}</Tag>
              <Tag>{lvl.title}</Tag>
              <Tag tone="mint">Racha {user.racha_dias} días</Tag>
              {user.rol !== 'usuario' ? <Tag tone="lime">{user.rol === 'admin' ? 'Administrador' : 'Editor'}</Tag> : null}
            </div>
          </div>
          <div style={{ minWidth: 220 }}>
            <div className="row-between" style={{ marginBottom: 8 }}>
              <span className="muted small">
                {xpLabel(user.xp)} / {lvl.nextXp ? xpLabel(lvl.nextXp) : xpLabel(lvl.xp)} XP
              </span>
              <span className="muted small">{lvl.progress}%</span>
            </div>
            <ProgressBar value={lvl.progress} />
            <p className="muted small" style={{ marginTop: 8 }}>
              {lvl.isMax ? 'Nivel máximo alcanzado' : `${xpLabel(lvl.xpToNext)} XP para el nivel ${lvl.level + 1}`}
            </p>
          </div>
        </div>
      </Card>

      <div className="grid-4" style={{ marginBottom: 20 }}>
        <StatCard label="XP total" value={xpLabel(user.xp)} icon={Star} />
        <StatCard label="Racha" value={`${user.racha_dias} d`} icon={Flame} />
        <StatCard label="Saldo virtual" value={`${xpLabel(user.saldo_virtual)} BG`} icon={Wallet} hint="Sin valor monetario" />
        <StatCard label="Lecciones" value={done.length} icon={BookOpen} />
      </div>

      <div className="home-grid">
        <div className="stack">
          <Recommendations />
          <Card>
            <div className="row-between">
              <p className="eyebrow">Actividad</p>
              <Button variant="ghost" size="sm" onClick={() => onNavigate('simulation')}>
                <Activity size={14} /> Simulador
              </Button>
            </div>
            <h3 style={{ fontSize: 17, margin: '6px 0 12px' }}>Simulaciones recientes</h3>
            {history.length ? (
              history.slice(0, 6).map((s) => (
                <div key={s.id} className="upcoming-item">
                  <span className="when">{formatDate(s.fecha)}</span>
                  <span className="teams" style={{ fontSize: 12.5 }}>
                    {s.equipo_local ? `${s.equipo_local} vs ${s.equipo_visit}` : 'Simulación'}
                    <div className="muted small">{s.resultado_elegido}</div>
                  </span>
                  <span className="odd" style={{ color: (s.delta_saldo || 0) >= 0 ? 'var(--mint)' : 'var(--danger)' }}>
                    {s.resultado === 'pendiente' ? 'Pendiente' : `${s.delta_saldo > 0 ? '+' : ''}${s.delta_saldo} BG`}
                  </span>
                </div>
              ))
            ) : (
              <EmptyState title="Sin simulaciones todavía" text="Tu historial de prácticas aparecerá aquí." />
            )}
          </Card>
        </div>

        <div className="stack">
          <Card>
            <p className="eyebrow">Niveles por XP</p>
            <h3 style={{ fontSize: 17, margin: '6px 0 12px' }}>Tu escala de progreso</h3>
            {LEVELS.map((l) => {
              const reached = user.xp >= l.xp
              return (
                <div key={l.level} className="upcoming-item">
                  <span className="when" style={{ color: reached ? 'var(--accent)' : 'var(--muted-2)', fontWeight: 700 }}>
                    Nivel {l.level}
                  </span>
                  <span className="teams" style={{ fontSize: 12.5 }}>
                    {l.title}
                  </span>
                  <span className="odd" style={{ color: reached ? 'var(--text)' : 'var(--muted-2)' }}>
                    {xpLabel(l.xp)} XP
                  </span>
                </div>
              )
            })}
          </Card>

          <Card>
            <div className="row" style={{ gap: 10, flexWrap: 'wrap' }}>
              <Tag tone="mint">
                <Trophy size={11} /> {progress.data?.achievements?.length ?? 0} logros
              </Tag>
              <Tag>{progress.data?.missions?.filter((m) => m.reclamada).length ?? 0} misiones reclamadas</Tag>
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
