import { Target, BookOpen, CheckCircle2, Activity, BarChart3, Gift, Loader2 } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { api } from '../api/client.js'
import { PageHeader, Card, Button, Tag, ProgressBar, EmptyState } from '../components/ui.jsx'

const iconMap = { book: BookOpen, check: CheckCircle2, activity: Activity, chart: BarChart3, Lección: BookOpen, Quiz: CheckCircle2, Simulación: Activity, Análisis: BarChart3 }

export default function Missions({ notify, onXp }) {
  const missions = useApi('/missions')
  const list = Array.isArray(missions.data) ? missions.data : missions.data?.items || []

  async function claim(m) {
    try {
      const r = await api.post(`/missions/${m.id}/claim`)
      notify?.(`Misión reclamada · +${r.xp} XP`)
      onXp?.()
      missions.reload()
    } catch (e) {
      notify?.(e.message)
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Misiones diarias"
        title="Objetivos de hoy"
        description="Completa misiones para reforzar hábitos de estudio y gana XP extra. La recompensa se acredita en tu cuenta al reclamarla."
      />

      {missions.loading ? (
        <Card>
          <span className="muted small">
            <Loader2 size={14} className="spin" /> Cargando misiones…
          </span>
        </Card>
      ) : list.length ? (
        <div className="grid-2">
          {list.map((m) => {
            const progress = Math.min(m.progreso || 0, m.objetivo || 1)
            const complete = progress >= (m.objetivo || 1)
            const claimed = !!m.reclamada
            const Icon = iconMap[m.tipo] || Target
            return (
              <Card key={m.id} className={`mission-card ${complete ? 'done' : ''}`} hover>
                <div className="mission-icon">
                  <Icon size={19} />
                </div>
                <div style={{ flex: 1 }}>
                  <div className="row-between">
                    <Tag tone={complete ? 'mint' : 'neutral'}>{m.tipo}</Tag>
                    <span className="chip chip-accent">+{m.xp} XP</span>
                  </div>
                  <h3 style={{ fontSize: 16, margin: '10px 0 6px' }}>{m.titulo}</h3>
                  <p className="muted small">{m.descripcion}</p>
                  <div style={{ margin: '12px 0 10px' }}>
                    <div className="row-between" style={{ marginBottom: 6 }}>
                      <span className="muted small">
                        {progress} / {m.objetivo}
                      </span>
                      {claimed ? <span className="muted small">Reclamada</span> : null}
                    </div>
                    <ProgressBar value={(progress / (m.objetivo || 1)) * 100} tone={complete ? 'mint' : 'default'} thin />
                  </div>
                  <Button size="sm" variant={complete && !claimed ? 'primary' : 'secondary'} disabled={!complete || claimed} onClick={() => claim(m)}>
                    {claimed ? 'Reclamada' : complete ? (<><Gift size={14} /> Reclamar XP</>) : 'En progreso'}
                  </Button>
                </div>
              </Card>
            )
          })}
        </div>
      ) : (
        <EmptyState title="Sin misiones activas" text="Las misiones diarias las gestiona el equipo desde el panel de administración." />
      )}

      <Card style={{ marginTop: 22 }}>
        <p className="eyebrow">Cómo funcionan</p>
        <p className="muted small">
          El progreso se actualiza automáticamente al usar la plataforma: completar lecciones, responder quizzes, ejecutar
          simulaciones y revisar partidos. Cada misión reclamada suma XP y actualiza tu nivel.
        </p>
      </Card>
    </>
  )
}
