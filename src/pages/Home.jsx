import { Flame, Star, RefreshCw, Loader2, ArrowRight, GraduationCap } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api, xpLabel } from '../api/client.js'
import { levelFromXp } from '../data/levels.js'
import { SectionHeader, Button, ProgressBar, Card, Tag, EmptyState } from '../components/ui.jsx'
import { LiveMatchCard, UpcomingList, FeaturedMatch } from '../components/MatchCards.jsx'

function MatchHighlight({ match, onOpen }) {
  const odds = match.cuota_local
    ? {
        home: match.cuota_local,
        draw: match.cuota_empate || 3.2,
        away: match.cuota_visit || 3.4,
      }
    : null
  return (
    <div className="featured-match">
      <div className="featured-top">
        <span className="when">
          {match.liga} · {match.fecha ? new Date(match.fecha).toLocaleString('es-ES', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'Por confirmar'}
        </span>
        <span className={match.estado === 'en_vivo' ? 'btn-live' : 'tag'}>{match.estado === 'en_vivo' ? 'EN VIVO' : match.estado === 'finalizado' ? 'FINALIZADO' : 'PRÓXIMO'}</span>
      </div>
      <div className="match-teams">
        <div className="team-block">
          {match.logo_local ? <img className="team-avatar" src={match.logo_local} alt={match.equipo_local} style={{ background: 'var(--panel-2)' }} /> : <div className="team-avatar" style={{ background: 'var(--panel-3)' }}>{match.equipo_local?.[0]}</div>}
          <strong>{match.equipo_local}</strong>
          {match.marcador_local != null ? <small>{match.marcador_local}</small> : <small>Local</small>}
        </div>
        <div className="match-vs">
          <div className="vs">VS</div>
          <div className="league">{match.estado === 'finalizado' ? `${match.marcador_local} - ${match.marcador_visit}` : match.liga}</div>
        </div>
        <div className="team-block">
          {match.logo_visit ? <img className="team-avatar" src={match.logo_visit} alt={match.equipo_visit} style={{ background: 'var(--panel-2)' }} /> : <div className="team-avatar" style={{ background: 'var(--panel-3)' }}>{match.equipo_visit?.[0]}</div>}
          <strong>{match.equipo_visit}</strong>
          {match.marcador_visit != null ? <small>{match.marcador_visit}</small> : <small>Visitante</small>}
        </div>
      </div>
      {odds ? (
        <div className="odds-row">
          <div className="odd-cell">
            <span className="label">Local</span>
            <span className="value">{Number(match.cuota_local).toFixed(2)}</span>
          </div>
          <div className="odd-cell">
            <span className="label">Empate</span>
            <span className="value">{Number(match.cuota_empate).toFixed(2)}</span>
          </div>
          <div className="odd-cell">
            <span className="label">Visitante</span>
            <span className="value">{Number(match.cuota_visit).toFixed(2)}</span>
          </div>
        </div>
      ) : (
        <p className="muted small" style={{ textAlign: 'center', marginTop: 12 }}>
          Cuotas no publicadas para este partido.
        </p>
      )}
      <div className="row-between" style={{ marginTop: 16 }}>
        <span className="muted small">{match.id_externo ? 'Datos reales de ESPN' : 'Partido registrado'}</span>
        <Button variant="secondary" size="sm" onClick={onOpen}>
          Analizar partido <ArrowRight size={14} />
        </Button>
      </div>
    </div>
  )
}

export default function Home({ user, onNavigate, notify, search }) {
  const progress = useApi('/progress')
  const matches = useApi('/matches')
  const lvl = levelFromXp(user.xp)

  const all = matches.data?.items || matches.data || []
  const list = Array.isArray(all) ? all : []
  const live = list.filter((m) => m.estado === 'en_vivo')
  const upcoming = list.filter((m) => m.estado === 'programado')
  const featured = live[0] || upcoming[0] || list[0]

  async function syncMatches() {
    try {
      const r = await api.post('/matches/sync', {})
      if (r.aviso) notify?.(r.aviso)
      else if (r.errores?.length) notify?.(`Sincronizado: ${r.sincronizados} partidos (sin datos de ${r.errores.join(', ')})`)
      else notify?.(`Sincronizado: ${r.sincronizados} partidos · ${r.liquidadas} simulaciones liquidadas`)
      matches.reload()
    } catch (e) {
      notify?.(e.message)
    }
  }

  return (
    <>
      <div className="row-between" style={{ marginBottom: 22, flexWrap: 'wrap', gap: 14 }}>
        <div>
          <p className="eyebrow">Panel principal</p>
          <h1 style={{ fontSize: 'clamp(26px, 3.2vw, 34px)' }}>Hola, {user.nombre.split(' ')[0]}.</h1>
          <p className="muted" style={{ marginTop: 6 }}>
            Continúa tu recorrido: aprende, responde, simula y progresa.
          </p>
        </div>
        <div className="row" style={{ gap: 10, flexWrap: 'wrap' }}>
          <span className="chip chip-accent">
            <Flame size={13} /> Racha {user.racha_dias} {user.racha_dias === 1 ? 'día' : 'días'}
          </span>
          <span className="chip">
            <Star size={13} color="var(--accent)" /> {xpLabel(user.xp)} XP
          </span>
          <Button onClick={() => onNavigate('learn')}>
            <GraduationCap size={15} /> Continuar aprendiendo
          </Button>
        </div>
      </div>

      <div className="home-grid">
        <div className="stack" style={{ gap: 26 }}>
          <section>
            <SectionHeader
              eyebrow="Partido destacado"
              title="Scores"
              actionLabel="Ver todos"
              onAction={() => onNavigate('scores')}
            />
            {featured ? (
              <MatchHighlight match={featured} onOpen={() => onNavigate('simulation')} />
            ) : (
              <Card>
                {matches.loading ? (
                  <span className="muted small">
                    <Loader2 size={14} className="spin" /> Cargando partidos…
                  </span>
                ) : (
                  <>
                    <EmptyState
                      title="Sin partidos disponibles"
                      text="Sincroniza las ligas para cargar el calendario real."
                      actionLabel="Sincronizar ahora"
                      onAction={syncMatches}
                    />
                  </>
                )}
              </Card>
            )}
          </section>

          <Card>
            <div className="row-between" style={{ flexWrap: 'wrap', gap: 12 }}>
              <div>
                <p className="eyebrow">Siguiente paso</p>
                <h3 style={{ fontSize: 17 }}>Ruta recomendada</h3>
                <p className="muted small" style={{ marginTop: 6, maxWidth: 460 }}>
                  {progress.data?.completedLessons?.length
                    ? `Llevas ${progress.data.completedLessons.length} lecciones completadas. Retoma tu ruta y gana XP con cada cuestionario.`
                    : 'Empieza por Fundamentos: entiende las cuotas y la probabilidad básica antes de simular.'}
                </p>
              </div>
              <Button onClick={() => onNavigate('learn')}>Abrir Aprendizaje</Button>
            </div>
          </Card>
        </div>

        <div className="stack" style={{ gap: 26 }}>
          <section>
            <SectionHeader
              eyebrow="Actualización"
              title="Partidos en vivo"
              actionLabel={
                user.rol !== 'usuario' ? (
                  <span onClick={syncMatches}>
                    <RefreshCw size={12} style={{ verticalAlign: -2 }} /> Sincronizar
                  </span>
                ) : null
              }
              onAction={user.rol !== 'usuario' ? syncMatches : () => onNavigate('scores')}
            />
            {live.length ? (
              live.slice(0, 3).map((m) => (
                <LiveMatchCard
                  key={m.id}
                  match={{
                    period: m.estado === 'en_vivo' ? 'EN VIVO' : m.fecha ? new Date(m.fecha).toLocaleDateString('es-ES', { day: 'numeric', month: 'short' }) : '—',
                    home: m.equipo_local,
                    away: m.equipo_visit,
                    score: `${m.marcador_local ?? 0} - ${m.marcador_visit ?? 0}`,
                    possessionHome: m.posesion_local ?? 50,
                    possessionAway: m.posesion_visit ?? 50,
                  }}
                  onOpen={() => onNavigate('simulation')}
                />
              ))
            ) : (
              <Card>
                <EmptyState title="Sin partidos en vivo ahora mismo" text="Consulta la agenda de próximos partidos o sincroniza las ligas." />
              </Card>
            )}
          </section>

          <section>
            <SectionHeader eyebrow="Agenda" title="Próximos partidos" />
            {upcoming.length ? (
              <UpcomingList
                matches={upcoming.slice(0, 5).map((m) => ({
                  id: m.id,
                  when: m.fecha ? new Date(m.fecha).toLocaleString('es-ES', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : '—',
                  home: m.equipo_local,
                  away: m.equipo_visit,
                  league: m.liga,
                  odds: { home: m.cuota_local || 0 },
                }))}
              />
            ) : (
              <Card>
                <EmptyState title="Agenda vacía" text="Los próximos partidos aparecen tras la sincronización." />
              </Card>
            )}
          </section>

          <Card>
            <p className="eyebrow">Tu progreso</p>
            <div className="row-between" style={{ margin: '10px 0 12px' }}>
              <strong style={{ fontFamily: 'var(--font-head)', fontSize: 18 }}>Nivel {lvl.level}</strong>
              <span className="muted small">
                {lvl.isMax ? 'Máximo' : `${xpLabel(lvl.xpToNext)} XP al siguiente`}
              </span>
            </div>
            <ProgressBar value={lvl.progress} />
            <div className="row" style={{ gap: 8, marginTop: 14, flexWrap: 'wrap' }}>
              <Tag tone="mint">{progress.data?.completedLessons?.length ?? 0} lecciones</Tag>
              <Tag>{xpLabel(user.saldo_virtual)} BG disponibles</Tag>
            </div>
            <Button variant="secondary" block style={{ marginTop: 14 }} onClick={() => onNavigate('profile')}>
              Ver mi perfil
            </Button>
          </Card>
        </div>
      </div>
    </>
  )
}
