import { useState } from 'react'
import { Newspaper, RefreshCw, Loader2, Swords } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api, xpLabel } from '../api/client.js'
import { probabilityFromOdd, impliedMargin } from '../utils/format.js'
import { PageHeader, SectionHeader, Card, Tag, EmptyState, Button } from '../components/ui.jsx'
import Ventana from '../components/Ventana.jsx'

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

export default function Scores({ search, onNavigate, notify, user }) {
  const matches = useApi('/matches')
  const [league, setLeague] = useState('todos')
  const [selected, setSelected] = useState(null)
  const q = (search || '').toLowerCase()

  const all = Array.isArray(matches.data) ? matches.data : matches.data?.items || []
  const filtered = all.filter((m) => {
    const okLeague = league === 'todos' || (m.liga || '').toLowerCase().includes(league.toLowerCase())
    const okQuery = !q || `${m.equipo_local} ${m.equipo_visit} ${m.liga}`.toLowerCase().includes(q)
    return okLeague && okQuery
  })
  const live = filtered.filter((m) => m.estado === 'en_vivo')
  const upcoming = filtered
    .filter((m) => m.estado === 'programado')
    .sort((a, b) => new Date(a.fecha || 0) - new Date(b.fecha || 0))
  const finished = filtered
    .filter((m) => m.estado === 'finalizado')
    .sort((a, b) => new Date(b.fecha || 0) - new Date(a.fecha || 0))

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

  function TeamLogo({ src, name }) {
    if (src) {
      return <img className="match-logo" src={src} alt={name || ''} loading="lazy" />
    }
    return <span className="match-logo match-logo-fallback">{(name || '?').trim().charAt(0).toUpperCase()}</span>
  }

  function MatchRow({ m }) {
    return (
      <button type="button" className="lesson-row" onClick={() => setSelected(m)}>
        <span className="match-logos">
          <TeamLogo src={m.logo_local} name={m.equipo_local} />
          <TeamLogo src={m.logo_visit} name={m.equipo_visit} />
        </span>
        <span className="meta">
          <strong>
            {m.equipo_local} vs {m.equipo_visit}
          </strong>
          <small>
            {m.liga} ·{' '}
            {m.fecha ? new Date(m.fecha).toLocaleString('es-ES', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'Por confirmar'}
            {m.estado === 'finalizado' ? ` · ${m.marcador_local}-${m.marcador_visit}` : ''}
            {m.estado === 'en_vivo' ? ' · EN VIVO' : ''}
          </small>
        </span>
        {m.cuota_local ? <Tag tone="lime">{Number(m.cuota_local).toFixed(2)}</Tag> : <Tag>—</Tag>}
      </button>
    )
  }

  return (
    <>
      <PageHeader
        eyebrow="Deportes"
        title="Scores y partidos"
        description="Calendario y resultados con datos reales de ESPN, convertidos en cuotas decimales para el análisis educativo."
        action={
          user.rol !== 'usuario' ? (
            <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={sync}>
              <RefreshCw size={14} /> Sincronizar ligas
            </Button>
          ) : null
        }
      />

      <div className="tabs" style={{ marginBottom: 24 }}>
        {LEAGUE_FILTERS.map((l) => (
          <button key={l.id} type="button" className={`tab ${league === l.id ? 'active' : ''}`} onClick={() => setLeague(l.id)}>
            {l.label}
          </button>
        ))}
      </div>

      {matches.loading ? (
        <Card>
          <span className="muted small">
            <Loader2 size={14} className="spin" /> Cargando partidos…
          </span>
        </Card>
      ) : (
        <div className="home-grid">
          <div className="stack" style={{ gap: 24 }}>
            <section>
              <SectionHeader eyebrow="En juego" title={`Partidos en vivo (${live.length})`} />
              {live.length ? live.map((m) => <MatchRow key={m.id} m={m} />) : <Card><EmptyState title="Ahora mismo sin partidos en vivo" text="Consulta la agenda o los resultados recientes." /></Card>}
            </section>
            <section>
              <SectionHeader eyebrow="Agenda" title={`Próximos (${upcoming.length})`} />
              {upcoming.length ? upcoming.map((m) => <MatchRow key={m.id} m={m} />) : <Card><EmptyState title="Sin próximos partidos" text="Sincroniza las ligas para cargar el calendario." /></Card>}
            </section>
            <section>
              <SectionHeader eyebrow="Resultados" title={`Finalizados (${finished.length})`} />
              {finished.length ? finished.map((m) => <MatchRow key={m.id} m={m} />) : <Card><EmptyState title="Sin resultados recientes" text="Los resultados reales cargan con la sincronización." /></Card>}
            </section>
          </div>

          <div className="stack" style={{ gap: 24 }}>
            <Card>
              <p className="eyebrow">Cómo leer las cuotas</p>
              <p className="muted" style={{ fontSize: 13.5, margin: '10px 0 14px' }}>
                La probabilidad implícita es 1 / cuota decimal. Si sumas las implícitas de todos los resultados, el total supera el 100%: ese exceso es el margen del mercado.
              </p>
              <Button variant="secondary" size="sm" onClick={() => onNavigate('learn')}>
                Ver lección de cuotas
              </Button>
            </Card>
            <Card>
              <div className="row" style={{ gap: 10, alignItems: 'flex-start' }}>
                <Swords size={18} color="var(--accent)" style={{ marginTop: 2 }} />
                <div>
                  <p className="eyebrow">Práctica</p>
                  <p className="muted small">
                    Selecciona un partido para ver su detalle y abrir directamente el simulador con el resultado que analices.
                  </p>
                </div>
              </div>
            </Card>
          </div>
        </div>
      )}

      <Ventana
        open={!!selected}
        onClose={() => setSelected(null)}
        eyebrow={selected?.liga}
        title={selected ? `${selected.equipo_local} vs ${selected.equipo_visit}` : ''}
        subtitle={selected?.fecha ? new Date(selected.fecha).toLocaleString('es-ES', { dateStyle: 'full', timeStyle: 'short' }) : ''}
        size="md"
        footer={
          <>
            <Button variant="secondary" onClick={() => setSelected(null)}>
              Cerrar
            </Button>
            <Button
              onClick={() => {
                setSelected(null)
                onNavigate('simulation')
              }}
            >
              <Newspaper size={15} /> Simular este escenario
            </Button>
          </>
        }
      >
        {selected ? (
          <>
            <div className="detail-hero">
              <div className="row-between" style={{ flexWrap: 'wrap', gap: 10 }}>
                <div className="row" style={{ gap: 12 }}>
                  {selected.logo_local ? <img src={selected.logo_local} alt="" style={{ width: 44, height: 44 }} /> : null}
                  <strong style={{ fontSize: 17 }}>{selected.equipo_local}</strong>
                  <span className="muted">vs</span>
                  <strong style={{ fontSize: 17 }}>{selected.equipo_visit}</strong>
                  {selected.logo_visit ? <img src={selected.logo_visit} alt="" style={{ width: 44, height: 44 }} /> : null}
                </div>
                <Tag tone={selected.estado === 'en_vivo' ? 'mint' : 'neutral'}>
                  {selected.estado === 'en_vivo' ? 'EN VIVO' : selected.estado === 'finalizado' ? `FINAL ${selected.marcador_local}-${selected.marcador_visit}` : 'PROGRAMADO'}
                </Tag>
              </div>
            </div>

            {selected.cuota_local ? (
              <>
                <p className="eyebrow">Cuotas decimales y probabilidad implícita</p>
                <div className="odds-row" style={{ marginBottom: 16 }}>
                  {[
                    ['Local', selected.cuota_local],
                    ['Empate', selected.cuota_empate],
                    ['Visitante', selected.cuota_visit],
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
                    {impliedMargin([Number(selected.cuota_local), Number(selected.cuota_empate), Number(selected.cuota_visit)].filter(Boolean))}%
                  </strong>
                </p>
              </>
            ) : (
              <p className="muted small">Este partido no tiene cuotas publicadas; aún puedes estudiar su contexto y estadísticas.</p>
            )}

            <div className="detail-hero" style={{ marginTop: 18 }}>
              <p className="eyebrow">Datos</p>
              <div className="row" style={{ gap: 8, flexWrap: 'wrap', marginTop: 8 }}>
                <Tag>{selected.id_externo ? `ESPN #${selected.id_externo}` : 'Registro interno'}</Tag>
                <Tag>{selected.liga}</Tag>
                {selected.posesion_local != null ? <Tag tone="mint">Posesión {selected.posesion_local}% / {selected.posesion_visit}%</Tag> : null}
              </div>
            </div>
          </>
        ) : null}
      </Ventana>
    </>
  )
}
