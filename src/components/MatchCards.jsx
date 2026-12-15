import { Eye, Heart, MessageCircle } from 'lucide-react'
import { probabilityFromOdd, impliedMargin } from '../utils/format.js'
import { Button, Tag } from './ui.jsx'

export function FeaturedMatch({ match, onExplore }) {
  return (
    <div className="featured-match">
      <div className="featured-top">
        <span className="when">{match.when}</span>
        <span className="btn-live">{match.status}</span>
      </div>
      <div className="match-teams">
        <div className="team-block">
          <div className="team-avatar" style={{ background: match.home.color }}>
            {match.home.letter}
          </div>
          <strong>{match.home.code}</strong>
          <small>{match.home.name}</small>
        </div>
        <div className="match-vs">
          <div className="vs">VS</div>
          <div className="league">{match.venue}</div>
        </div>
        <div className="team-block">
          <div className="team-avatar" style={{ background: match.away.color }}>
            {match.away.letter}
          </div>
          <strong>{match.away.code}</strong>
          <small>{match.away.name}</small>
        </div>
      </div>
      <div className="match-stats">
        <span>
          <Eye size={13} /> {match.viewers}
        </span>
        <span>
          <Heart size={13} /> {match.likes}
        </span>
        <span>
          <MessageCircle size={13} /> {match.comments}
        </span>
      </div>
      <div className="odds-row">
        <div className="odd-cell">
          <span className="label">Local</span>
          <span className="value">{match.odds.home.toFixed(2)}</span>
          <span className="impl">{probabilityFromOdd(match.odds.home)}% implícita</span>
        </div>
        <div className="odd-cell">
          <span className="label">Empate</span>
          <span className="value">{match.odds.draw.toFixed(2)}</span>
          <span className="impl">{probabilityFromOdd(match.odds.draw)}% implícita</span>
        </div>
        <div className="odd-cell">
          <span className="label">Visitante</span>
          <span className="value">{match.odds.away.toFixed(2)}</span>
          <span className="impl">{probabilityFromOdd(match.odds.away)}% implícita</span>
        </div>
      </div>
      <div className="row-between" style={{ marginTop: 16 }}>
        <span className="muted small">
          Margen del mercado: <strong style={{ color: 'var(--accent)' }}>{impliedMargin([match.odds.home, match.odds.draw, match.odds.away])}%</strong>
        </span>
        {onExplore ? (
          <Button variant="secondary" size="sm" onClick={onExplore}>
            Analizar partido
          </Button>
        ) : null}
      </div>
    </div>
  )
}

export function LiveMatchCard({ match, onOpen }) {
  return (
    <article className="live-card">
      <div className="live-top">
        <span className="period">{match.period}</span>
        <span className="status">EN VIVO</span>
      </div>
      <div className="live-score">
        <span className="team">{match.home}</span>
        <span className="score">{match.score}</span>
        <span className="team away">{match.away}</span>
      </div>
      <div className="poss">
        <div className="poss-legend">
          <span>
            {match.possessionHome}% <span className="muted">Posesión</span>
          </span>
          <span>
            <span className="muted">Posesión</span> {match.possessionAway}%
          </span>
        </div>
        <div className="poss-bar">
          <span style={{ width: `${match.possessionHome}%` }} />
        </div>
      </div>
      {onOpen ? (
        <Button variant="ghost" size="sm" onClick={onOpen}>
          Ver análisis →
        </Button>
      ) : null}
    </article>
  )
}

export function UpcomingList({ matches }) {
  return (
    <div className="card">
      {matches.map((m) => (
        <div key={m.id} className="upcoming-item">
          <span className="when">{m.when}</span>
          <span className="teams">
            {m.home} <span className="muted">vs</span> {m.away}
          </span>
          <Tag>{m.league}</Tag>
          <span className="odd">{m.odds.home.toFixed(2)}</span>
        </div>
      ))}
    </div>
  )
}

export function MatchCard({ m, onOpen, onSimulate }) {
  const fecha = m.fecha ? new Date(m.fecha) : null
  const hora = fecha ? fecha.toLocaleString('es-ES', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'Por confirmar'
  const enVivo = m.estado === 'en_vivo'
  const finalizado = m.estado === 'finalizado'
  return (
    <article className="match-card">
      <div className="match-card-top">
        <span className="tag">{m.liga}</span>
        <span className={`match-status ${m.estado}`}>{enVivo ? 'EN VIVO' : finalizado ? 'FINALIZADO' : 'PR�XIMO'}</span>
      </div>
      <div className="match-card-teams">
        <div className="mc-team">
          {m.logo_local ? (
            <img className="mc-logo" src={m.logo_local} alt="" loading="lazy" />
          ) : (
            <span className="mc-logo mc-logo-fb">{(m.equipo_local || '?').charAt(0)}</span>
          )}
          <strong>{m.equipo_local}</strong>
        </div>
        <div className="mc-vs">
          {finalizado || m.marcador_local != null ? (
            <span className="mc-score">
              {m.marcador_local ?? 0} - {m.marcador_visit ?? 0}
            </span>
          ) : (
            <span className="mc-vs-txt">VS</span>
          )}
          <small>{hora}</small>
        </div>
        <div className="mc-team">
          {m.logo_visit ? (
            <img className="mc-logo" src={m.logo_visit} alt="" loading="lazy" />
          ) : (
            <span className="mc-logo mc-logo-fb">{(m.equipo_visit || '?').charAt(0)}</span>
          )}
          <strong>{m.equipo_visit}</strong>
        </div>
      </div>
      <div className="match-card-odds">
        {m.cuota_local ? (
          <>
            <span className="mc-odd"><em>1</em> {Number(m.cuota_local).toFixed(2)}</span>
            <span className="mc-odd"><em>X</em> {Number(m.cuota_empate || 0).toFixed(2)}</span>
            <span className="mc-odd"><em>2</em> {Number(m.cuota_visitante || m.cuota_visit || 0).toFixed(2)}</span>
          </>
        ) : (
          <span className="muted small">Sin cuotas publicadas</span>
        )}
      </div>
      <div className="match-card-actions">
        <button type="button" className="btn btn-secondary btn-sm" onClick={onOpen}>Detalle</button>
        {!finalizado && (
          <button type="button" className="btn btn-primary btn-sm" onClick={onSimulate}>Simular</button>
        )}
      </div>
    </article>
  )
}
