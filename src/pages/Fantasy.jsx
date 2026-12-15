import { useMemo, useState } from 'react'
import { Shield, Plus, Check, Users, Loader2, Info, X } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api } from '../api/client.js'
import { PageHeader, Card, Button, Tag, EmptyState, ProgressBar } from '../components/ui.jsx'

const BUDGET = 60
const POSITIONS = ['POR', 'DEF', 'MED', 'DEL']
const POS_LABEL = { POR: 'Porteros', DEF: 'Defensas', MED: 'Centrocampistas', DEL: 'Delanteros' }
const POS_SLOTS = { POR: 1, DEF: 4, MED: 4, DEL: 2 }

export default function Fantasy({ notify, onXp }) {
  const players = useApi('/fantasy/players')
  const lineups = useApi('/fantasy/lineups')
  const [selected, setSelected] = useState([])
  const [tab, setTab] = useState('POR')
  const [busy, setBusy] = useState(false)
  const [saved, setSaved] = useState(false)

  const all = Array.isArray(players.data) ? players.data : players.data?.items || []
  const lineup = useMemo(() => selected.map((id) => all.find((p) => p.id === id)).filter(Boolean), [selected, all])
  const spend = lineup.reduce((a, p) => a + Number(p.precio || 0), 0)
  const avgForm = lineup.length ? lineup.reduce((a, p) => a + Number(p.forma || 0), 0) / lineup.length : 0
  const visible = all.filter((p) => p.posicion === tab)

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
        description="Selecciona jugadores por posición, vigila el presupuesto y publica tu plantilla. Un ejercicio de análisis bajo restricciones: no hay premios en dinero."
      />

      <div className="sim-workspace">
        {/* Jugadores por posición */}
        <div>
          <div className="tabs" style={{ marginBottom: 14 }}>
            {POSITIONS.map((pos) => {
              const n = lineup.filter((p) => p.posicion === pos).length
              return (
                <button key={pos} type="button" className={`tab ${tab === pos ? 'active' : ''}`} onClick={() => setTab(pos)}>
                  {POS_LABEL[pos]} · {n}/{POS_SLOTS[pos]}
                </button>
              )
            })}
          </div>

          {players.loading ? (
            <Card>
              <span className="muted small">
                <Loader2 size={14} className="spin" /> Cargando jugadores…
              </span>
            </Card>
          ) : visible.length ? (
            <div className="sim-picker" style={{ maxHeight: '68vh' }}>
              {visible.map((p) => {
                const isSel = selected.includes(p.id)
                const formPct = Math.min(100, (Number(p.forma) / 10) * 100)
                return (
                  <div key={p.id} className={`player-row ${isSel ? 'selected' : ''}`}>
                    <span className="player-ava">{(p.nombre || '?').charAt(0)}</span>
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <strong style={{ fontSize: 13 }}>{p.nombre}</strong>
                      <div className="muted small row" style={{ gap: 8, marginTop: 2 }}>
                        {p.equipo}
                        <span className="form-bar" title={`Forma ${Number(p.forma).toFixed(1)}`}>
                          <span style={{ width: `${formPct}%` }} />
                        </span>
                        {Number(p.forma).toFixed(1)}
                      </div>
                    </div>
                    <span className="chip">{Number(p.precio).toFixed(1)} M</span>
                    <button
                      type="button"
                      className={`btn ${isSel ? 'btn-secondary' : 'btn-primary'} btn-sm`}
                      style={{ width: 34, padding: 0, borderRadius: '50%', height: 34 }}
                      onClick={() => toggle(p.id)}
                      aria-label={isSel ? `Quitar a ${p.nombre}` : `Añadir a ${p.nombre}`}
                    >
                      {isSel ? <X size={14} /> : <Plus size={14} />}
                    </button>
                  </div>
                )
              })}
            </div>
          ) : (
            <EmptyState title="Sin jugadores disponibles" text="El plantel fantasy se gestiona desde el panel de administración." />
          )}
        </div>

        {/* Tu once */}
        <aside className="sim-panel">
          <Card>
            <div className="row-between">
              <div>
                <p className="eyebrow">Tu plantilla</p>
                <h3 style={{ fontSize: 18 }}>{selected.length} / 11 jugadores</h3>
              </div>
              <Users size={20} color="var(--accent)" />
            </div>

            <div className="form-pitch" style={{ margin: '14px 0' }}>
              {POSITIONS.map((pos) => (
                <div key={pos} className="pitch-line">
                  <span className="pos-name">{pos}</span>
                  <div className="pitch-slots">
                    {Array.from({ length: POS_SLOTS[pos] }).map((_, i) => {
                      const p = lineup.filter((x) => x.posicion === pos)[i]
                      return p ? (
                        <span key={i} className="pitch-slot filled">
                          <strong>{p.nombre}</strong>
                          {Number(p.precio).toFixed(1)} M
                        </span>
                      ) : (
                        <span key={i} className="pitch-slot">
                          Vacante
                        </span>
                      )
                    })}
                  </div>
                </div>
              ))}
            </div>

            <div className="row-between" style={{ margin: '10px 0 6px' }}>
              <span className="muted small">Presupuesto usado</span>
              <strong style={{ color: spend > BUDGET ? 'var(--danger)' : 'var(--accent)' }}>
                {spend.toFixed(1)} / {BUDGET} M
              </strong>
            </div>
            <ProgressBar value={(spend / BUDGET) * 100} thin />
            <div className="row-between" style={{ margin: '12px 0 8px' }}>
              <span className="muted small">Forma media</span>
              <strong>{avgForm.toFixed(2)}</strong>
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
                  No elijas solo por nombre: revisa la barra de forma, el rol y el calendario. El presupuesto limita la
                  exposición, igual que una banca virtual.
                </p>
              </div>
            </div>
          </Card>

          {myLineups.length ? (
            <Card>
              <p className="eyebrow">Plantillas publicadas</p>
              <p className="muted small" style={{ marginTop: 8 }}>
                {myLineups.length} plantilla(s) guardada(s) en tu cuenta.
              </p>
            </Card>
          ) : null}
        </aside>
      </div>
    </>
  )
}
