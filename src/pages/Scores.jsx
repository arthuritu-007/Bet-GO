import { useState } from 'react'
import { featuredMatch, liveMatches, upcomingMatches, leagues } from '../data/sports.js'
import { FeaturedMatch, LiveMatchCard, UpcomingList } from '../components/MatchCards.jsx'
import { PageHeader, SectionHeader, Card, Tag, EmptyState } from '../components/ui.jsx'
import { probabilityFromOdd, impliedMargin } from '../utils/format.js'

export default function Scores({ search, onNavigate }) {
  const [league, setLeague] = useState('todos')
  const q = (search || '').toLowerCase()

  const upcoming = upcomingMatches.filter((m) => {
    const matchesLeague = league === 'todos' || m.league.toLowerCase().includes(league)
    const matchesQuery = !q || `${m.home} ${m.away} ${m.league}`.toLowerCase().includes(q)
    return matchesLeague && matchesQuery
  })

  return (
    <>
      <PageHeader
        eyebrow="Deportes"
        title="Scores y partidos"
        description="Consulta marcadores, cuotas y probabilidad implícita de partidos de demostración. Los datos son informativos y educativos."
      />

      <div className="tabs" style={{ marginBottom: 24 }}>
        <button type="button" className={`tab ${league === 'todos' ? 'active' : ''}`} onClick={() => setLeague('todos')}>
          Todos
        </button>
        {leagues.map((l) => (
          <button
            key={l.id}
            type="button"
            className={`tab ${league === l.id ? 'active' : ''}`}
            onClick={() => setLeague(l.id)}
          >
            {l.name}
          </button>
        ))}
      </div>

      <div className="home-grid">
        <div className="stack" style={{ gap: 24 }}>
          <section>
            <SectionHeader eyebrow="Partido destacado" title="En juego" />
            <FeaturedMatch match={featuredMatch} onExplore={() => onNavigate('simulation')} />
          </section>

          <section>
            <SectionHeader eyebrow="Mercado educativo" title="Cómo leer estas cuotas" />
            <Card>
              <p className="muted" style={{ fontSize: 13.5, marginBottom: 14 }}>
                La probabilidad implícita es 1 / cuota. La suma de todos los resultados supera el 100%: esa diferencia es el
                margen del mercado. Practica el cálculo con datos reales de tu liga favorita.
              </p>
              <div className="grid-3">
                {[featuredMatch.odds.home, featuredMatch.odds.draw, featuredMatch.odds.away].map((o, i) => (
                  <div key={i} className="odd-cell">
                    <span className="label">{['Local', 'Empate', 'Visitante'][i]}</span>
                    <span className="value">{o.toFixed(2)}</span>
                    <span className="impl">{probabilityFromOdd(o)}% implícita</span>
                  </div>
                ))}
              </div>
              <p className="muted small" style={{ marginTop: 12 }}>
                Margen total:{' '}
                <strong style={{ color: 'var(--accent)' }}>
                  {impliedMargin([featuredMatch.odds.home, featuredMatch.odds.draw, featuredMatch.odds.away])}%
                </strong>
              </p>
            </Card>
          </section>
        </div>

        <div className="stack" style={{ gap: 24 }}>
          <section>
            <SectionHeader eyebrow="Actualización" title="Partidos en vivo" />
            {liveMatches.map((m) => (
              <LiveMatchCard key={m.id} match={m} onOpen={() => onNavigate('simulation')} />
            ))}
          </section>

          <section>
            <SectionHeader eyebrow="Agenda" title="Próximos partidos" />
            {upcoming.length ? (
              <UpcomingList matches={upcoming} />
            ) : (
              <EmptyState title="Sin resultados" text="Prueba con otra liga u otro término de búsqueda." />
            )}
          </section>

          <Card>
            <p className="eyebrow">Aviso</p>
            <div className="row" style={{ alignItems: 'flex-start', gap: 10 }}>
              <Tag tone="lime">18+</Tag>
              <p className="muted small">
                BetGO es una plataforma educativa. No acepta depósitos ni retiros y no ofrece apuestas con dinero real. Las
                cuotas mostradas son datos de demostración con fines de aprendizaje.
              </p>
            </div>
          </Card>
        </div>
      </div>
    </>
  )
}
