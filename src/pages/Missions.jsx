import { Target, BookOpen, CheckCircle2, Activity, BarChart3, Gift } from 'lucide-react'
import { missions } from '../data/gamification.js'
import { PageHeader, Card, Button, Tag, ProgressBar } from '../components/ui.jsx'

const iconMap = { book: BookOpen, check: CheckCircle2, activity: Activity, chart: BarChart3 }

export default function Missions({ state, onClaimMission }) {
  return (
    <>
      <PageHeader
        eyebrow="Misiones diarias"
        title="Objetivos de hoy"
        description="Completa misiones cortas para reforzar hábitos de estudio y ganar XP extra. Reclama la recompensa cuando la misión esté completa."
      />

      <div className="grid-2">
        {missions.map((m) => {
          const progress = Math.min(state.missionProgress[m.id] || 0, m.target)
          const complete = progress >= m.target
          const claimed = state.claimedMissions.includes(m.id)
          const Icon = iconMap[m.icon] || Target
          return (
            <Card key={m.id} className={`mission-card ${complete ? 'done' : ''}`} hover>
              <div className="mission-icon">
                <Icon size={19} />
              </div>
              <div style={{ flex: 1 }}>
                <div className="row-between">
                  <Tag tone={complete ? 'mint' : 'neutral'}>{m.type}</Tag>
                  <span className="chip chip-accent">+{m.xp} XP</span>
                </div>
                <h3 style={{ fontSize: 16, margin: '10px 0 6px' }}>{m.title}</h3>
                <p className="muted small">{m.description}</p>
                <div style={{ margin: '12px 0 10px' }}>
                  <div className="row-between" style={{ marginBottom: 6 }}>
                    <span className="muted small">
                      {progress} / {m.target}
                    </span>
                    {claimed ? <span className="muted small">Reclamada</span> : null}
                  </div>
                  <ProgressBar value={(progress / m.target) * 100} tone={complete ? 'mint' : 'default'} thin />
                </div>
                <Button
                  size="sm"
                  variant={complete && !claimed ? 'primary' : 'secondary'}
                  disabled={!complete || claimed}
                  onClick={() => onClaimMission(m.id, m.xp)}
                >
                  {claimed ? 'Reclamada' : complete ? <><Gift size={14} /> Reclamar XP</> : 'En progreso'}
                </Button>
              </div>
            </Card>
          )
        })}
      </div>

      <Card style={{ marginTop: 22 }}>
        <p className="eyebrow">Cómo funcionan</p>
        <p className="muted small">
          El progreso de las misiones se actualiza automáticamente al usar la plataforma: completar lecciones, responder
          quizzes, ejecutar simulaciones y revisar partidos. Las misiones se reinician en cada ciclo diario de la demostración.
        </p>
      </Card>
    </>
  )
}
