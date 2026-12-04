import {
  Footprints,
  Brain,
  Map,
  Star,
  Percent,
  BarChart3,
  Activity,
  Wallet,
  Flame,
  Award,
  Shield,
} from 'lucide-react'
import { achievements } from '../data/gamification.js'
import { PageHeader, Card, Tag } from '../components/ui.jsx'

const iconMap = {
  footprints: Footprints,
  brain: Brain,
  map: Map,
  star: Star,
  percent: Percent,
  chart: BarChart3,
  activity: Activity,
  wallet: Wallet,
  flame: Flame,
  award: Award,
  shield: Shield,
}

export default function Achievements({ state }) {
  const unlocked = state.achievements
  return (
    <>
      <PageHeader
        eyebrow="Logros"
        title="Tus insignias de progreso"
        description={`${unlocked.length} de ${achievements.length} desbloqueados. Los logros reconocen constancia, criterio y disciplina de proceso.`}
      />

      <div className="grid-3">
        {achievements.map((a) => {
          const Icon = iconMap[a.icon] || Award
          const has = unlocked.includes(a.id)
          return (
            <Card key={a.id} className={`ach-card ${has ? '' : 'locked'}`} hover>
              <div className="ach-icon">
                <Icon size={22} />
              </div>
              <h3 style={{ fontSize: 15.5 }}>{a.title}</h3>
              <p className="muted small">{a.description}</p>
              <Tag tone={has ? 'lime' : 'neutral'}>{has ? 'Desbloqueado' : a.condition}</Tag>
            </Card>
          )
        })}
      </div>
    </>
  )
}
