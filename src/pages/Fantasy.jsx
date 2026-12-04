import { useMemo, useState } from 'react'
import { Shield, Plus, Check, Users } from 'lucide-react'
import { fantasyPlayers, fantasyPositions } from '../data/sports.js'
import { PageHeader, Card, Button, Tag, EmptyState, ProgressBar } from '../components/ui.jsx'
import { formatNumber } from '../utils/format.js'

const BUDGET = 60

export default function Fantasy({ state, onSaveLineup }) {
  const [selected, setSelected] = useState([])
  const [saved, setSaved] = useState(false)

  const lineup = useMemo(() => selected.map((id) => fantasyPlayers.find((p) => p.id === id)).filter(Boolean), [selected])
  const spend = lineup.reduce((a, p) => a + p.price, 0)
  const avgForm = lineup.length ? lineup.reduce((a, p) => a + p.form, 0) / lineup.length : 0

  function toggle(id) {
    setSaved(false)
    setSelected((prev) => {
      if (prev.includes(id)) return prev.filter((x) => x !== id)
      if (prev.length >= 11) return prev
      return [...prev, id]
    })
  }

  function publish() {
    if (!lineup.length) return
    onSaveLineup(lineup.map((p) => p.id))
    setSaved(true)
  }

  return (
    <>
      <PageHeader
        eyebrow="Fantasy educativo"
        title="Arma tu once de análisis"
        description="Selecciona jugadores con presupuesto virtual, interpreta su forma y publica tu plantilla. Es una herramienta de práctica: no hay premios en dinero."
      />

      <div className="home-grid">
        <div className="stack" style={{ gap: 18 }}>
          {fantasyPositions.map((pos) => (
            <Card key={pos}>
              <div className="row-between" style={{ marginBottom: 12 }}>
                <div>
                  <p className="eyebrow">{pos}</p>
                  <h3 style={{ fontSize: 16 }}>
                    {pos === 'POR' ? 'Porteros' : pos === 'DEF' ? 'Defensas' : pos === 'MED' ? 'Centrocampistas' : 'Delanteros'}
                  </h3>
                </div>
                <Tag>{lineup.filter((p) => p.pos === pos).length} / 3</Tag>
              </div>
              {fantasyPlayers
                .filter((p) => p.pos === pos)
                .map((p) => {
                  const isSel = selected.includes(p.id)
                  return (
                    <div key={p.id} className={`player-row ${isSel ? 'selected' : ''}`}>
                      <span className="pos-badge">{p.pos}</span>
                      <div style={{ flex: 1 }}>
                        <strong style={{ fontSize: 13 }}>{p.name}</strong>
                        <div className="muted small">
                          {p.team} · Forma {p.form.toFixed(1)}
                        </div>
                      </div>
                      <span className="chip">{p.price.toFixed(1)} M</span>
                      <Button size="sm" variant={isSel ? 'secondary' : 'primary'} onClick={() => toggle(p.id)}>
                        {isSel ? <Check size={14} /> : <Plus size={14} />}
                        {isSel ? '' : ''}
                      </Button>
                    </div>
                  )
                })}
            </Card>
          ))}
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
                    <span className="when">{p.pos}</span>
                    <span className="teams" style={{ fontSize: 12.5 }}>
                      {p.name}
                    </span>
                    <span className="odd">{p.price.toFixed(1)}</span>
                  </div>
                ))
              ) : (
                <EmptyState title="Once vacío" text="Añade jugadores desde la lista para construir tu plantilla." />
              )}
            </div>
            <Button block onClick={publish} disabled={!lineup.length || spend > BUDGET}>
              <Shield size={15} /> Publicar plantilla (+12 XP)
            </Button>
            {saved ? (
              <p className="muted small" style={{ marginTop: 10, color: 'var(--mint)' }}>
                Plantilla publicada. Has ganado XP por analizar y decidir.
              </p>
            ) : null}
          </Card>

          <Card>
            <p className="eyebrow">Criterio fantasy</p>
            <p className="muted small">
              No elijas solo por nombre: revisa la forma (últimos partidos), el rol en el equipo y el calendario. El presupuesto
              limita la exposición, igual que una banca virtual. Equilibrar el once es un ejercicio de análisis bajo restricciones.
            </p>
          </Card>

          {state.fantasyLineups.length ? (
            <Card>
              <p className="eyebrow">Plantillas publicadas</p>
              <p className="muted small" style={{ marginTop: 8 }}>
                {formatNumber(state.fantasyLineups.length)} plantillas guardadas en este navegador.
              </p>
            </Card>
          ) : null}
        </div>
      </div>
    </>
  )
}
