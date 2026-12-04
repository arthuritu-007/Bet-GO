import { useEffect } from 'react'
import { Flame, Star } from 'lucide-react'
import { leagues, featuredMatch, liveMatches, upcomingMatches, news } from '../data/sports.js'
import { levelFromXp } from '../data/levels.js'
import { FeaturedMatch, LiveMatchCard, UpcomingList } from '../components/MatchCards.jsx'
import { SectionHeader, Button, ProgressBar, Card } from '../components/ui.jsx'
import { formatNumber } from '../utils/format.js'

export default function Home({ state, onNavigate, onRegisterLiveView, search }) {
  const lvl = levelFromXp(state.xp)
  const name = state.session.name || 'Estudiante'

  useEffect(() => {
    onRegisterLiveView()
    // Se registra una única consulta por montaje como "revisión de partido en vivo".
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <>
      <div className="row-between" style={{ marginBottom: 22, flexWrap: 'wrap', gap: 14 }}>
        <div>
          <p className="eyebrow">Panel principal</p>
          <h1 style={{ fontSize: 'clamp(26px, 3.2vw, 34px)' }}>Hola, {name.split(' ')[0]}.</h1>
          <p className="muted" style={{ marginTop: 6 }}>
            Continúa tu recorrido: aprende, responde, simula y progresa.
          </p>
        </div>
        <div className="row" style={{ gap: 10, flexWrap: 'wrap' }}>
          <span className="chip chip-accent">
            <Flame size={13} /> Racha {state.streak} {state.streak === 1 ? 'día' : 'días'}
          </span>
          <span className="chip">
            <Star size={13} color="var(--accent)" /> {formatNumber(state.xp)} XP
          </span>
          <Button onClick={() => onNavigate('learn')}>Continuar aprendiendo</Button>
        </div>
      </div>

      <div className="tabs" style={{ marginBottom: 26 }}>
        {leagues.map((l, i) => (
          <button key={l.id} type="button" className={`tab ${i === 0 ? 'active' : ''}`}>
            {l.name}
          </button>
        ))}
      </div>

      <div className="home-grid">
        <div className="stack" style={{ gap: 26 }}>
          <section>
            <SectionHeader
              eyebrow="Partido destacado"
              title="Scores"
              actionLabel="Ver todo"
              onAction={() => onNavigate('scores')}
            />
            <FeaturedMatch match={featuredMatch} onExplore={() => onNavigate('simulation')} />
          </section>

          {news.map((n) => (
            <article key={n.id} className="news-card">
              <div className="news-head">
                <div className="news-avatar">FC</div>
                <div>
                  <strong>{n.source}</strong>
                  <small>
                    {n.author} · {n.age}
                  </small>
                </div>
              </div>
              <div className="news-body">
                <p className="eyebrow">{n.badge}</p>
                <h3>{n.title}</h3>
                <p>{n.text}</p>
                <Button variant="primary" size="sm" onClick={() => onNavigate('learn')}>
                  {n.cta}
                </Button>
                <div className="news-watermark">
                  {n.watermark.split(' ').map((w) => (
                    <div key={w}>{w}</div>
                  ))}
                </div>
              </div>
            </article>
          ))}
        </div>

        <div className="stack" style={{ gap: 26 }}>
          <section>
            <SectionHeader
              eyebrow="Actualización"
              title="Partidos en vivo"
              actionLabel="Ver todo"
              onAction={() => onNavigate('scores')}
            />
            {liveMatches.map((m) => (
              <LiveMatchCard key={m.id} match={m} onOpen={() => onNavigate('simulation')} />
            ))}
          </section>

          <section>
            <SectionHeader eyebrow="Agenda" title="Próximos partidos" />
            <UpcomingList matches={upcomingMatches.slice(0, 4)} />
          </section>

          <Card>
            <p className="eyebrow">Tu progreso</p>
            <div className="row-between" style={{ margin: '10px 0 12px' }}>
              <strong style={{ fontFamily: 'var(--font-head)', fontSize: 18 }}>Nivel {lvl.level}</strong>
              <span className="muted small">
                {lvl.isMax ? 'Máximo' : `${formatNumber(lvl.xpToNext)} XP al siguiente`}
              </span>
            </div>
            <ProgressBar value={lvl.progress} />
            <p className="muted small" style={{ marginTop: 12 }}>
              {state.completedLessons.length} lecciones completadas · Saldo virtual {formatNumber(state.balance)} BG
            </p>
            <Button variant="secondary" block style={{ marginTop: 14 }} onClick={() => onNavigate('profile')}>
              Ver mi perfil
            </Button>
          </Card>
        </div>
      </div>
    </>
  )
}
