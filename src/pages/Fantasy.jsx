import { useMemo, useState } from 'react'
import { Shield, Plus, Check, Users, Loader2, Info } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api } from '../api/client.js'
import { PageHeader, Card, Button, Tag, EmptyState, ProgressBar } from '../components/ui.jsx'

const BUDGET = 60
const POSITIONS = ['POR', 'DEF', 'MED', 'DEL']

export default function Fantasy({ notify, onXp }) {
  const players = useApi('/fantasy/players')
  const lineups = useApi('/fantasy/lineups')
  const [selected, setSelected] = useState([])
  const [busy, setBusy] = useState(false)
  const [saved, setSaved] = useState(false)

  const all = Array.isArray(players.data) ? players.data : players.data?.items || []
  const lineup = useMemo(() => selected.map((id) => all.find((p) => p.id === id)).filter(Boolean), [selected, all])
  const spend = lineup.reduce((a, p) => a + Number(p.precio || 0), 0)
  const avgForm = lineup.length ? lineup.reduce((a, p) => a + Number(p.forma || 0), 0) / lineup.length : 0

  function toggle(id) {
    setSaved(false)
    setSelected((prev) => {
      if (prev.includes(id)) return prev.filter((x) => x !== id)
      if (prev.length >= 11) return prev
      return [...prev, id]
    })
  }

  async function publish() {
    if (!lineup.length) return
    setBusy(true)
    try {
      await api.post('/fantasy/lineups', { jugador_ids: selected })
      setSaved(true)
      notify?.('Plantilla publicada · +12 XP')
      onXp?.()
      lineups.reload()
    } catch (e) {
      notify?.(e.message)
    } finally {
      setBusy(false)
    }
  }

  const myLineups = Array.isArray(lineups.data) ? lineups.data : lineups.data?.items || []

  return (
    <>
      <PageHeader
        eyebrow="Fantasy educativo"
        title="Arma tu once de análisis"
        description="Selecciona jugadores con presupuesto, interpreta su forma y publica tu plantilla. Es un ejercicio de análisis bajo restricciones: no hay premios en dinero."
      />

      <div className="home-grid">
        <div className="stack" style={{ gap: 18 }}>
          {players.loading ? (
            <Card>
              <span className="muted small">
                <Loader2 size={14} className="spin" /> Cargando jugadores…
              </span>
            </Card>
          ) : all.length ? (
            POSITIONS.map((pos) => (
              <Card key={pos}>
                <div className="row-between" style={{ marginBottom: 12 }}>
                  <div>
                    <p className="eyebrow">{pos}</p>
                    <h3 style={{ fontSize: 16 }}>
                      {pos === 'POR' ? 'Porteros' : pos === 'DEF' ? 'Defensas' : pos === 'MED' ? 'Centrocampistas' : 'Delanteros'}
                    </h3>
                  </div>
                  <Tag>{lineup.filter((p) => p.posicion === pos).length} seleccionados</Tag>
                </div>
                {all
                  .filter((p) => p.posicion === pos)
                  .map((p) => {
                    const isSel = selected.includes(p.id)
                    return (
                      <div key={p.id} className={`player-row ${isSel ? 'selected' : ''}`}>
                        <span className="pos-badge">{p.posicion}</span>
                        <div style={{ flex: 1 }}>
                          <strong style={{ fontSize: 13 }}>{p.nombre}</strong>
                          <div className="muted small">
                            {p.equipo} · Forma {Number(p.forma).toFixed(1)}
                          </div>
                        </div>
                        <span className="chip">{Number(p.precio).toFixed(1)} M</span>
                        <Button size="sm" variant={isSel ? 'secondary' : 'primary'} onClick={() => toggle(p.id)} aria-label={isSel ? 'Quitar' : 'Añadir'}>
                          {isSel ? <Check size={14} /> : <Plus size={14} />}
                        </Button>
                      </div>
                    )
                  })}
              </Card>
            ))
          ) : (
            <EmptyState title="Sin jugadores disponibles" text="El plantel fantasy se gestiona desde el panel de administración." />
          )}
        </div>

        <div className="stack" style={{ gap: 18 }}>
          <Card>
            <div className="row-between">
              <div>
                <p className="eyebrow">Tu plantilla</p>
                <h3 style={{ fontSize: 18 }}>{selected.length} / 11 jugadores</h3>
              </div>
              <Users size={20} color="var(--accent)" />
            </div>
            <div className="row-between" style={{ margin: '16px 0 8px' }}>
              <span className="muted small">Presupuesto usado</span>
              <strong style={{ color: spend > BUDGET ? 'var(--danger)' : 'var(--accent)' }}>
                {spend.toFixed(1)} / {BUDGET} M
              </strong>
            </div>
            <ProgressBar value={(spend / BUDGET) * 100} thin />
            <div className="row-between" style={{ margin: '16px 0 8px' }}>
              <span className="muted small">Forma media</span>
              <strong>{avgForm.toFixed(2)}</strong>
            </div>
            <div style={{ margin: '16px 0' }}>
              {lineup.length ? (
                lineup.map((p) => (
                  <div key={p.id} className="upcoming-item">
                    <span className="when">{p.posicion}</span>
                    <span className="teams" style={{ fontSize: 12.5 }}>
                      {p.nombre}
                    </span>
                    <span className="odd">{Number(p.precio).toFixed(1)}</span>
                  </div>
                ))
              ) : (
                <EmptyState title="Once vacío" text="Añade jugadores para construir tu plantilla." />
              )}
            </div>
            <Button block onClick={publish} disabled={!lineup.length || spend > BUDGET || busy}>
              {busy ? <Loader2 size={15} className="spin" /> : <Shield size={15} />} Publicar plantilla (+12 XP)
            </Button>
            {saved ? (
              <p className="muted small" style={{ marginTop: 10, color: 'var(--mint)' }}>
                Plantilla publicada y guardada en tu cuenta.
              </p>
            ) : null}
          </Card>

          <Card>
            <div className="row" style={{ gap: 10, alignItems: 'flex-start' }}>
              <Info size={17} color="var(--accent)" style={{ marginTop: 2 }} />
              <div>
                <p className="eyebrow">Criterio fantasy</p>
                <p className="muted small">
                  No elijas solo por nombre: revisa la forma, el rol y el calendario. El presupuesto limita la exposición,
                  igual que una banca virtual. Equilibrar el once es un ejercicio de análisis bajo restricciones.
                </p>
              </div>
            </div>
          </Card>

          {myLineups.length ? (
            <Card>
              <p className="eyebrow">Plantillas publicadas</p>
              <p className="muted small" style={{ marginTop: 8 }}>
                {myLineups.length} plantillas guardadas en tu cuenta.
              </p>
            </Card>
          ) : null}
        </div>
      </div>
    </>
  )
}
