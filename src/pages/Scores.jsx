import { useState } from 'react'
import { Newspaper, RefreshCw, Loader2, Swords, CalendarDays, ChevronDown, ChevronUp } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api } from '../api/client.js'
import { probabilityFromOdd, impliedMargin } from '../utils/format.js'
import { PageHeader, SectionHeader, Card, Tag, EmptyState, Button } from '../components/ui.jsx'
import Ventana from '../components/Ventana.jsx'
import { MatchCard } from '../components/MatchCards.jsx'

const LEAGUE_FILTERS = [
  { id: 'todos', label: 'Todos' },
  { id: 'LaLiga', label: 'LaLiga' },
  { id: 'Premier League', label: 'Premier' },
  { id: 'Serie A', label: 'Serie A' },
  { id: 'Bundesliga', label: 'Bundesliga' },
  { id: 'NFL', label: 'NFL' },
  { id: 'NBA', label: 'NBA' },
  { id: 'NHL', label: 'NHL' },
]

function dayKey(fecha) {
  const d = fecha ? new Date(fecha) : null
  return d && !Number.isNaN(d.getTime()) ? d.toISOString().slice(0, 10) : 'sin-fecha'
}

function dayLabel(fecha) {
  const d = fecha ? new Date(fecha) : null
  if (!d || Number.isNaN(d.getTime())) return 'Por confirmar'
  const hoy = new Date()
  const dif = Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate())) / 86400000)
  if (dif === 0) return 'Hoy'
  if (dif === 1) return 'Mañana'
  if (dif === -1) return 'Ayer'
  return d.toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long' })
}

function groupByDay(matches) {
  const map = new Map()
  for (const m of matches) {
    const key = dayKey(m.fecha)
    if (!map.has(key)) map.set(key, { key, label: dayLabel(m.fecha), items: [] })
    map.get(key).items.push(m)
  }
  return [...map.values()]
}

export default function Scores({ search, onNavigate, notify, user }) {
  const matches = useApi('/matches')
  const [league, setLeague] = useState('todos')
  const [selected, setSelected] = useState(null)
  const [dayLimit, setDayLimit] = useState(3)
  const [showFinished, setShowFinished] = useState(false)
  const q = (search || '').toLowerCase()

  const all = Array.isArray(matches.data) ? matches.data : matches.data?.items || []
  const filtered = all.filter((m) => {
    const okLeague = league === 'todos' || (m.liga || '').toLowerCase().includes(league.toLowerCase())
    const okQuery = !q || `${m.equipo_local} ${m.equipo_visitante} ${m.liga}`.toLowerCase().includes(q)
    return okLeague && okQuery
  })

  const live = filtered.filter((m) => m.estado === 'en_vivo')
  const upcoming = filtered
    .filter((m) => m.estado === 'programado')
    .sort((a, b) => new Date(a.fecha || 0) - new Date(b.fecha || 0))
  const finished = filtered
    .filter((m) => m.estado === 'finalizado')
    .sort((a, b) => new Date(b.fecha || 0) - new Date(a.fecha || 0))

  const upcomingGroups = groupByDay(upcoming)
  const visibleGroups = upcomingGroups.slice(0, dayLimit)
  const finishedGroups = groupByDay(finished)
  const visibleFinished = showFinished ? finishedGroups.slice(0, 2) : []

  async function sync() {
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
      <PageHeader
        eyebrow="Deportes"
        title="Scores y partidos"
        description="Calendario y resultados con datos reales de ESPN y OpenLigaDB, organizados por día y convertidos en cuotas decimales para el análisis educativo."
        action={
          user.rol !== 'usuario' ? (
            <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={sync}>
              <RefreshCw size={14} /> Sincronizar ligas
            </Button>
          ) : null
        }
      />

      <div className="tabs" style={{ marginBottom: 18 }}>
        {LEAGUE_FILTERS.map((l) => (
          <button key={l.id} type="button" className={`tab ${league === l.id ? 'active' : ''}`} onClick={() => { setLeague(l.id); setDayLimit(3) }}>
            {l.label}
          </button>
        ))}
      </div>

      <div className="info-strip">
        <Card>
          <p className="eyebrow">Cómo leer las cuotas</p>
          <p className="muted small">
            La probabilidad implícita es 1 / cuota decimal. Si sumas las implícitas de todos los resultados, el total supera el
            100%: ese exceso es el margen del mercado.
          </p>
          <Button variant="secondary" size="sm" style={{ marginTop: 10 }} onClick={() => onNavigate('learn')}>
            Ver lección de cuotas
          </Button>
        </Card>
        <Card>
          <p className="eyebrow">
            <Swords size={12} style={{ verticalAlign: -2 }} /> Práctica
          </p>
          <p className="muted small">
            Selecciona un partido para ver su detalle con estadísticas y probabilidades, o envíalo directamente al simulador con
            el resultado que analices.
          </p>
        </Card>
      </div>

      {matches.loading ? (
        <Card>
          <span className="muted small">
            <Loader2 size={14} className="spin" /> Cargando partidos…
          </span>
        </Card>
      ) : (
        <>
          {live.length ? (
            <section className="day-section">
              <div className="day-head">
                <h3>En juego</h3>
                <span className="muted">{live.length} partido(s) en vivo ahora mismo</span>
              </div>
              <div className="match-grid">
                {live.map((m) => (
                  <MatchCard key={m.id} m={m} onOpen={() => setSelected(m)} onSimulate={() => onNavigate('simulation')} />
                ))}
              </div>
            </section>
          ) : (
            <Card style={{ marginBottom: 24 }}>
              <EmptyState title="Ahora mismo sin partidos en vivo" text="Consulta la agenda por días o los resultados recientes." />
            </Card>
          )}

          <section className="day-section">
            <div className="day-head">
              <h3>Agenda</h3>
              <span className="muted">
                <CalendarDays size={12} style={{ verticalAlign: -2 }} /> {upcoming.length} próximos en {upcomingGroups.length} jornada(s)
              </span>
            </div>

            {visibleGroups.map((g) => (
              <div key={g.key} style={{ marginBottom: 22 }}>
                <div className="row-between" style={{ marginBottom: 10 }}>
                  <h4 style={{ fontSize: 15, textTransform: 'capitalize' }}>{g.label}</h4>
                  <span className="muted small">{g.items.length} partido(s)</span>
                </div>
                <div className="match-grid">
                  {g.items.map((m) => (
                    <MatchCard key={m.id} m={m} onOpen={() => setSelected(m)} onSimulate={() => onNavigate('simulation')} />
                  ))}
                </div>
              </div>
            ))}

            {dayLimit < upcomingGroups.length ? (
              <Button variant="secondary" onClick={() => setDayLimit((n) => n + 3)}>
                <ChevronDown size={14} /> Ver más días ({upcomingGroups.length - dayLimit} jornadas)
              </Button>
            ) : upcomingGroups.length ? (
              <p className="muted small">Has visto todas las jornadas de la agenda.</p>
            ) : (
              <EmptyState title="Sin próximos partidos" text="Sincroniza las ligas para cargar el calendario." />
            )}
          </section>

          <section className="day-section">
            <div className="day-head">
              <h3>Resultados</h3>
              <button type="button" className="section-link" onClick={() => setShowFinished((v) => !v)}>
                {showFinished ? <ChevronUp size={13} style={{ verticalAlign: -2 }} /> : <ChevronDown size={13} style={{ verticalAlign: -2 }} />}
                {showFinished ? ' Ocultar resultados' : ` Ver resultados recientes (${finished.length})`}
              </button>
            </div>
            {visibleFinished.map((g) => (
              <div key={g.key} style={{ marginBottom: 22 }}>
                <div className="row-between" style={{ marginBottom: 10 }}>
                  <h4 style={{ fontSize: 15, textTransform: 'capitalize' }}>{g.label}</h4>
                  <span className="muted small">{g.items.length} partido(s)</span>
                </div>
                <div className="match-grid">
                  {g.items.map((m) => (
                    <MatchCard key={m.id} m={m} onOpen={() => setSelected(m)} />
                  ))}
                </div>
              </div>
            ))}
            {showFinished && finishedGroups.length > 2 ? (
              <p className="muted small">Mostrando las jornadas más recientes. Usa los filtros de liga para acotar la búsqueda.</p>
            ) : null}
          </section>
        </>
      )}

      <Ventana
        open={!!selected}
        onClose={() => setSelected(null)}
        eyebrow={selected?.liga}
        title={selected ? `${selected.equipo_local} vs ${selected.equipo_visitante}` : ''}
        subtitle={selected?.fecha ? new Date(selected.fecha).toLocaleString('es-ES', { dateStyle: 'full', timeStyle: 'short' }) : ''}
        size="md"
        footer={
          <>
            <Button variant="secondary" onClick={() => setSelected(null)}>
              Cerrar
            </Button>
            {selected?.estado !== 'finalizado' ? (
              <Button
                onClick={() => {
                  setSelected(null)
                  onNavigate('simulation')
                }}
              >
                <Newspaper size={15} /> Simular este escenario
              </Button>
            ) : null}
          </>
        }
      >
        {selected ? (
          <>
            <div className="detail-hero">
              <div className="match-card-teams">
                <div className="mc-team">
                  {selected.logo_local ? (
                    <img className="mc-logo" src={selected.logo_local} alt="" />
                  ) : (
                    <span className="mc-logo mc-logo-fb">{(selected.equipo_local || '?').charAt(0)}</span>
                  )}
                  <strong>{selected.equipo_local}</strong>
                </div>
                <div className="mc-vs">
                  {selected.marcador_local != null ? (
                    <span className="mc-score">
                      {selected.marcador_local} - {selected.marcador_visit}
                    </span>
                  ) : (
                    <span className="mc-vs-txt">VS</span>
                  )}
                  <small>
                    {selected.estado === 'en_vivo' ? 'EN VIVO' : selected.estado === 'finalizado' ? 'FINALIZADO' : 'PRÓXIMO'}
                  </small>
                </div>
                <div className="mc-team">
                  {selected.logo_visit ? (
                    <img className="mc-logo" src={selected.logo_visit} alt="" />
                  ) : (
                    <span className="mc-logo mc-logo-fb">{(selected.equipo_visitante || '?').charAt(0)}</span>
                  )}
                  <strong>{selected.equipo_visitante}</strong>
                </div>
              </div>
            </div>

            {selected.cuota_local ? (
              <>
                <p className="eyebrow">Cuotas decimales y probabilidad implícita</p>
                <div className="odds-row" style={{ marginBottom: 16 }}>
                  {[
                    ['Local', selected.cuota_local],
                    ['Empate', selected.cuota_empate],
                    ['Visitante', selected.cuota_visitante ?? selected.cuota_visit],
                  ].map(([label, odd]) =>
                    odd ? (
                      <div key={label} className="odd-cell">
                        <span className="label">{label}</span>
                        <span className="value">{Number(odd).toFixed(2)}</span>
                        <span className="impl">{probabilityFromOdd(Number(odd))}% implícita</span>
                      </div>
                    ) : null,
                  )}
                </div>
                <p className="muted small">
                  Margen del mercado:{' '}
                  <strong style={{ color: 'var(--accent)' }}>
                    {impliedMargin([Number(selected.cuota_local), Number(selected.cuota_empate), Number(selected.cuota_visitante ?? selected.cuota_visit)].filter(Boolean))}%
                  </strong>
                </p>
              </>
            ) : (
              <p className="muted small">Este partido no tiene cuotas publicadas; aún puedes estudiar su contexto y estadísticas.</p>
            )}

            <div className="detail-hero" style={{ marginTop: 18 }}>
              <p className="eyebrow">Datos</p>
              <div className="row" style={{ gap: 8, flexWrap: 'wrap', marginTop: 8 }}>
                <Tag>{selected.id_externo ? `Fuente #${selected.id_externo}` : 'Registro interno'}</Tag>
                <Tag>{selected.liga}</Tag>
              </div>
            </div>
          </>
        ) : null}
      </Ventana>
    </>
  )
}
