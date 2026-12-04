import { Footprints, Brain, Map, Star, Percent, BarChart3, Activity, Wallet, Flame, Award, Shield, Loader2 } from 'lucide-react'
import { useApi } from '../hooks/useAuth.jsx'
import { PageHeader, Card, Tag, EmptyState } from '../components/ui.jsx'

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

export default function Achievements() {
  const data = useApi('/achievements')
  const list = Array.isArray(data.data) ? data.data : data.data?.items || []
  const unlocked = list.filter((a) => a.desbloqueado)

  return (
    <>
      <PageHeader
        eyebrow="Logros"
        title="Tus insignias de progreso"
        description={`${unlocked.length} de ${list.length} desbloqueados. Reconocen constancia, criterio y disciplina de proceso.`}
      />

      {data.loading ? (
        <Card>
          <span className="muted small">
            <Loader2 size={14} className="spin" /> Cargando logros…
          </span>
        </Card>
      ) : list.length ? (
        <div className="grid-3">
          {list.map((a) => {
            const Icon = iconMap[a.icono] || Award
            const has = !!a.desbloqueado
            return (
              <Card key={a.id} className={`ach-card ${has ? '' : 'locked'}`} hover>
                <div className="ach-icon">
                  <Icon size={22} />
                </div>
                <h3 style={{ fontSize: 15.5 }}>{a.titulo}</h3>
                <p className="muted small">{a.descripcion}</p>
                <Tag tone={has ? 'lime' : 'neutral'}>{has ? 'Desbloqueado' : a.condicion}</Tag>
              </Card>
            )
          })}
        </div>
      ) : (
        <EmptyState title="Sin logros configurados" text="El equipo docente define los logros desde el panel de administración." />
      )}
    </>
  )
}
