import { useState } from 'react'
import { Users, GraduationCap, Newspaper, Activity, Target, Award, Settings2, BarChart3, ShieldAlert } from 'lucide-react'
import { adminMetrics } from '../data/gamification.js'
import { routes } from '../data/content.js'
import { missions, achievements } from '../data/gamification.js'
import { liveMatches, upcomingMatches } from '../data/sports.js'
import { PageHeader, Card, StatCard, Tag, Button, ProgressBar } from '../components/ui.jsx'
import { formatNumber } from '../utils/format.js'

const TABS = [
  { id: 'overview', label: 'Resumen', icon: BarChart3 },
  { id: 'users', label: 'Usuarios', icon: Users },
  { id: 'content', label: 'Contenido', icon: GraduationCap },
  { id: 'sports', label: 'Partidos', icon: Newspaper },
  { id: 'gamification', label: 'Gamificación', icon: Target },
  { id: 'config', label: 'Configuración', icon: Settings2 },
]

const demoUsers = [
  { id: 1, name: 'Valeria S.', email: 'valeria@betgo.demo', xp: 14250, level: 9, status: 'Activo' },
  { id: 2, name: 'Marcos T.', email: 'marcos@betgo.demo', xp: 11080, level: 8, status: 'Activo' },
  { id: 3, name: 'Lucía R.', email: 'lucia@betgo.demo', xp: 9640, level: 8, status: 'Activo' },
  { id: 4, name: 'Andrés P.', email: 'andres@betgo.demo', xp: 7210, level: 7, status: 'Suspendido' },
  { id: 5, name: 'Camila V.', email: 'camila@betgo.demo', xp: 6480, level: 7, status: 'Activo' },
]

export default function Admin({ onBack }) {
  const [tab, setTab] = useState('overview')

  return (
    <>
      <PageHeader
        eyebrow="Panel de administración"
        title="Gestión de BetGO"
        description="Vista exclusiva del rol Administrador: métricas, usuarios, contenido educativo, datos deportivos y gamificación."
        action={
          <Button variant="secondary" size="sm" style={{ marginTop: 12 }} onClick={onBack}>
            Volver a la app
          </Button>
        }
      />

      <div className="admin-banner">
        <ShieldAlert size={18} />
        Modo demostración: los datos mostrados son locales y de ejemplo. En producción esta sección requeriría autenticación
        con rol administrador.
      </div>

      <div className="tabs" style={{ marginBottom: 22 }}>
        {TABS.map((t) => (
          <button key={t.id} type="button" className={`tab ${tab === t.id ? 'active' : ''}`} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>

      {tab === 'overview' ? (
        <>
          <div className="grid-4" style={{ marginBottom: 20 }}>
            <StatCard label="Usuarios" value={formatNumber(adminMetrics.users)} hint={`+${adminMetrics.newThisWeek} esta semana`} icon={Users} />
            <StatCard label="Activos hoy" value={formatNumber(adminMetrics.activeToday)} icon={Activity} />
            <StatCard label="Lecciones completadas" value={formatNumber(adminMetrics.lessonsCompleted)} icon={GraduationCap} />
            <StatCard label="Simulaciones" value={formatNumber(adminMetrics.simulations)} icon={BarChart3} />
          </div>
          <div className="grid-2">
            <Card>
              <p className="eyebrow">Salud del sistema</p>
              <h3 style={{ fontSize: 17, margin: '8px 0 14px' }}>Actividad semanal</h3>
              {[
                { label: 'Nuevos registros', value: 78 },
                { label: 'Lecciones iniciadas', value: 92 },
                { label: 'Quizzes completados', value: 71 },
                { label: 'Simulaciones ejecutadas', value: 54 },
              ].map((row) => (
                <div key={row.label} style={{ marginBottom: 12 }}>
                  <div className="row-between" style={{ marginBottom: 5 }}>
                    <span className="muted small">{row.label}</span>
                    <span className="small">{row.value}%</span>
                  </div>
                  <ProgressBar value={row.value} thin />
                </div>
              ))}
            </Card>
            <Card>
              <p className="eyebrow">XP medio</p>
              <h3 style={{ fontSize: 30, margin: '10px 0' }}>{formatNumber(adminMetrics.avgXp)} XP</h3>
              <p className="muted small">
                Media de XP por usuario registrado. El nivel derivado es el Nivel 4. Úsalo para ajustar la dificultad de las
                misiones y los umbrales de nivel.
              </p>
              <div className="row" style={{ marginTop: 14, gap: 8, flexWrap: 'wrap' }}>
                <Tag tone="mint">Sistema operativo</Tag>
                <Tag>Base de datos: demo local</Tag>
              </div>
            </Card>
          </div>
        </>
      ) : null}

      {tab === 'users' ? (
        <Card className="card-lg">
          <div className="row-between" style={{ marginBottom: 14 }}>
            <div>
              <p className="eyebrow">Gestión de usuarios</p>
              <h3 style={{ fontSize: 18 }}>Cuentas registradas</h3>
            </div>
            <Button size="sm">Exportar CSV</Button>
          </div>
          <table className="table">
            <thead>
              <tr>
                <th>Usuario</th>
                <th>Correo</th>
                <th>Nivel</th>
                <th>XP</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {demoUsers.map((u) => (
                <tr key={u.id}>
                  <td>
                    <strong>{u.name}</strong>
                  </td>
                  <td className="muted">{u.email}</td>
                  <td>Nivel {u.level}</td>
                  <td style={{ color: 'var(--accent)', fontWeight: 700 }}>{formatNumber(u.xp)}</td>
                  <td>
                    <Tag tone={u.status === 'Activo' ? 'mint' : 'neutral'}>{u.status}</Tag>
                  </td>
                  <td>
                    <div className="row" style={{ gap: 6 }}>
                      <Button size="sm" variant="ghost">
                        Editar
                      </Button>
                      <Button size="sm" variant="ghost">
                        Suspender
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      ) : null}

      {tab === 'content' ? (
        <div className="grid-2">
          {routes.map((r) => (
            <Card key={r.id}>
              <div className="row-between">
                <div>
                  <p className="eyebrow">{r.tag}</p>
                  <h3 style={{ fontSize: 17 }}>{r.title}</h3>
                </div>
                <Tag tone="lime">{r.lessons.length} lecciones</Tag>
              </div>
              <p className="muted small" style={{ margin: '10px 0 12px' }}>
                {r.description}
              </p>
              {r.lessons.map((l) => (
                <div key={l.id} className="upcoming-item">
                  <span className="when">{l.minutes} min</span>
                  <span className="teams" style={{ fontSize: 12.5 }}>
                    {l.title}
                  </span>
                  <span className="odd" style={{ color: 'var(--mint)' }}>
                    {l.quiz.length} preguntas
                  </span>
                </div>
              ))}
              <Button size="sm" variant="secondary" style={{ marginTop: 12 }}>
                Editar ruta
              </Button>
            </Card>
          ))}
        </div>
      ) : null}

      {tab === 'sports' ? (
        <div className="grid-2">
          <Card>
            <p className="eyebrow">Partidos en vivo</p>
            <h3 style={{ fontSize: 17, margin: '8px 0 12px' }}>Publicados</h3>
            {liveMatches.map((m) => (
              <div key={m.id} className="upcoming-item">
                <span className="when">{m.period}</span>
                <span className="teams" style={{ fontSize: 12.5 }}>
                  {m.home} vs {m.away}
                </span>
                <span className="odd">{m.score}</span>
              </div>
            ))}
            <Button size="sm" variant="secondary" style={{ marginTop: 12 }}>
              Sincronizar API deportiva
            </Button>
          </Card>
          <Card>
            <p className="eyebrow">Agenda</p>
            <h3 style={{ fontSize: 17, margin: '8px 0 12px' }}>Próximos partidos</h3>
            {upcomingMatches.map((m) => (
              <div key={m.id} className="upcoming-item">
                <span className="when">{m.when}</span>
                <span className="teams" style={{ fontSize: 12.5 }}>
                  {m.home} vs {m.away}
                </span>
                <span className="odd">{m.odds.home.toFixed(2)}</span>
              </div>
            ))}
          </Card>
        </div>
      ) : null}

      {tab === 'gamification' ? (
        <div className="grid-2">
          <Card>
            <p className="eyebrow">Misiones activas</p>
            <h3 style={{ fontSize: 17, margin: '8px 0 12px' }}>Configuración de misiones</h3>
            {missions.map((m) => (
              <div key={m.id} className="upcoming-item">
                <span className="when">{m.type}</span>
                <span className="teams" style={{ fontSize: 12.5 }}>
                  {m.title}
                </span>
                <span className="odd">+{m.xp} XP</span>
              </div>
            ))}
            <Button size="sm" variant="secondary" style={{ marginTop: 12 }}>
              Crear misión
            </Button>
          </Card>
          <Card>
            <p className="eyebrow">Logros</p>
            <h3 style={{ fontSize: 17, margin: '8px 0 12px' }}>Insignias disponibles</h3>
            <div className="row" style={{ gap: 8, flexWrap: 'wrap' }}>
              {achievements.map((a) => (
                <Tag key={a.id} tone="lime">
                  {a.title}
                </Tag>
              ))}
            </div>
            <div className="row" style={{ marginTop: 16, gap: 10, flexWrap: 'wrap' }}>
              <Button size="sm" variant="secondary">
                Editar logros
              </Button>
              <Button size="sm" variant="secondary">
                <Award size={14} /> Recalcular niveles
              </Button>
            </div>
          </Card>
        </div>
      ) : null}

      {tab === 'config' ? (
        <Card className="card-lg">
          <p className="eyebrow">Configuración general</p>
          <h3 style={{ fontSize: 18, margin: '8px 0 14px' }}>Parámetros del sistema</h3>
          {[
            ['Modo mantenimiento', 'Desactivado'],
            ['Registro de usuarios', 'Abierto (demo local)'],
            ['API deportiva', 'Mock / datos de prueba'],
            ['Servicio de chatbot', 'Motor local de respuestas'],
            ['Umbral de edad', '18+ verificado en producción'],
            ['Dinero real', 'Deshabilitado permanentemente'],
          ].map(([k, v]) => (
            <div key={k} className="upcoming-item">
              <span className="teams" style={{ fontSize: 13 }}>
                {k}
              </span>
              <Tag tone="mint">{v}</Tag>
            </div>
          ))}
          <Button variant="primary" style={{ marginTop: 18 }}>
            Guardar configuración
          </Button>
        </Card>
      ) : null}
    </>
  )
}
