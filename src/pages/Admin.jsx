import { useCallback, useEffect, useState } from 'react'
import { Plus, Pencil, Trash2, Loader2, RefreshCw, ShieldCheck, Users, GraduationCap, Swords, Target, Award, BarChart3, Sparkles } from 'lucide-react'
import { api } from '../api/client.js'
import { useApi } from '../hooks/useAuth.jsx'
import { xpLabel } from '../api/client.js'
import { PageHeader, Card, Button, Tag, StatCard, EmptyState } from '../components/ui.jsx'
import Ventana from '../components/Ventana.jsx'
import AiLab from '../components/AiLab.jsx'

/* ---------- Panel CRUD genérico (ventana de edición) ---------- */

function CrudPanel({ title, hint, endpoint, columns, fields, rows, reload, canCreate = true, canDelete = true, notify }) {
  const [editing, setEditing] = useState(null) // null | {} (nuevo) | objeto
  const [form, setForm] = useState({})
  const [busy, setBusy] = useState(false)

  const openNew = useCallback(() => {
    const initial = {}
    fields.forEach((f) => {
      initial[f.name] = f.default ?? (f.type === 'number' ? 0 : '')
    })
    setForm(initial)
    setEditing({})
  }, [fields])

  const openEdit = useCallback(
    (row) => {
      const initial = {}
      fields.forEach((f) => {
        initial[f.name] = row[f.name] ?? (f.type === 'number' ? 0 : '')
      })
      setForm(initial)
      setEditing(row)
    },
    [fields],
  )

  async function save() {
    setBusy(true)
    try {
      const payload = {}
      fields.forEach((f) => {
        let v = form[f.name]
        if (f.type === 'number') v = Number(v)
        if (f.type === 'checkbox') v = v ? 1 : 0
        payload[f.name] = v
      })
      if (editing?.id) await api.patch(`${endpoint}/${editing.id}`, payload)
      else await api.post(endpoint, payload)
      notify?.('Guardado correctamente')
      setEditing(null)
      reload()
    } catch (e) {
      notify?.(e.message)
    } finally {
      setBusy(false)
    }
  }

  async function remove(row) {
    if (!window.confirm(`¿Eliminar el registro #${row.id}? Esta acción no se puede deshacer.`)) return
    try {
      await api.del(`${endpoint}/${row.id}`)
      notify?.('Registro eliminado')
      reload()
    } catch (e) {
      notify?.(e.message)
    }
  }

  return (
    <Card>
      <div className="row-between" style={{ marginBottom: 14, flexWrap: 'wrap', gap: 10 }}>
        <div>
          <p className="eyebrow">{title}</p>
          {hint ? <p className="muted small">{hint}</p> : null}
        </div>
        <div className="row" style={{ gap: 8 }}>
          <Button variant="ghost" size="sm" onClick={reload}>
            <RefreshCw size={14} />
          </Button>
          {canCreate ? (
            <Button size="sm" onClick={openNew}>
              <Plus size={14} /> Nuevo
            </Button>
          ) : null}
        </div>
      </div>

      {rows.length ? (
        <div style={{ overflowX: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                {columns.map((c) => (
                  <th key={c.key}>{c.label}</th>
                ))}
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id}>
                  {columns.map((c) => (
                    <td key={c.key}>{c.render ? c.render(row) : String(row[c.key] ?? '—')}</td>
                  ))}
                  <td>
                    <div className="row" style={{ gap: 6 }}>
                      <Button size="sm" variant="ghost" onClick={() => openEdit(row)} aria-label="Editar">
                        <Pencil size={14} />
                      </Button>
                      {canDelete ? (
                        <Button size="sm" variant="ghost" onClick={() => remove(row)} aria-label="Eliminar">
                          <Trash2 size={14} />
                        </Button>
                      ) : null}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <EmptyState title="Sin registros" text="Crea el primer registro con el botón «Nuevo»." />
      )}

      <Ventana
        open={!!editing}
        onClose={() => setEditing(null)}
        eyebrow={title}
        title={editing?.id ? `Editar registro #${editing.id}` : 'Nuevo registro'}
        size="md"
        footer={
          <>
            <Button variant="secondary" onClick={() => setEditing(null)}>
              Cancelar
            </Button>
            <Button onClick={save} disabled={busy}>
              {busy ? <Loader2 size={15} className="spin" /> : null} Guardar
            </Button>
          </>
        }
      >
        <div className="form-grid">
          {fields.map((f) => (
            <label key={f.name} className={`field ${f.type === 'textarea' ? 'span-2' : ''}`}>
              <span>{f.label}</span>
              {f.type === 'select' ? (
                <select value={form[f.name] ?? ''} onChange={(e) => setForm({ ...form, [f.name]: e.target.value })}>
                  {(f.options || []).map((o) => (
                    <option key={o.value} value={o.value}>
                      {o.label}
                    </option>
                  ))}
                </select>
              ) : f.type === 'textarea' ? (
                <textarea rows={4} value={form[f.name] ?? ''} onChange={(e) => setForm({ ...form, [f.name]: e.target.value })} />
              ) : (
                <input
                  type={f.type === 'number' ? 'number' : 'text'}
                  value={form[f.name] ?? ''}
                  onChange={(e) => setForm({ ...form, [f.name]: e.target.value })}
                  required={f.required}
                />
              )}
            </label>
          ))}
        </div>
      </Ventana>
    </Card>
  )
}

/* ---------- Definiciones por entidad ---------- */

const TABS = [
  { id: 'overview', label: 'Resumen', icon: BarChart3 },
  { id: 'ai', label: 'IA', icon: Sparkles },
  { id: 'users', label: 'Usuarios', icon: Users },
  { id: 'content', label: 'Contenido', icon: GraduationCap },
  { id: 'matches', label: 'Partidos', icon: Swords },
  { id: 'game', label: 'Gamificación', icon: Target },
]

export default function Admin({ user, notify }) {
  const [tab, setTab] = useState('overview')
  const metrics = useApi('/admin/metrics')
  const users = useApi('/admin/users')
  const courses = useApi('/courses')
  const matches = useApi('/matches')
  const missions = useApi('/missions')
  const achievements = useApi('/achievements')
  const [lessons, setLessons] = useState([])
  const [questions, setQuestions] = useState([])

  // Carga lecciones/preguntas del primer curso seleccionado para el CRUD de contenido.
  const [courseId, setCourseId] = useState(null)
  useEffect(() => {
    const list = Array.isArray(courses.data) ? courses.data : []
    if (!courseId && list.length) setCourseId(list[0].id)
  }, [courses.data, courseId])

  useEffect(() => {
    if (!courseId) return
    api
      .get(`/courses/${courseId}`)
      .then((d) => setLessons(d.lecciones || []))
      .catch(() => setLessons([]))
  }, [courseId])

  async function loadQuestions(lessonId) {
    try {
      const d = await api.get(`/lessons/${lessonId}/questions`)
      setQuestions(Array.isArray(d) ? d : d.items || [])
    } catch {
      setQuestions([])
    }
  }

  useEffect(() => {
    if (lessons.length) loadQuestions(lessons[0].id)
  }, [lessons])

  async function syncMatches() {
    try {
      const r = await api.post('/matches/sync', {})
      notify?.(`Sincronizado: ${r.sincronizados} partidos · ${r.liquidadas} simulaciones liquidadas`)
      matches.reload()
    } catch (e) {
      notify?.(e.message)
    }
  }

  const userList = Array.isArray(users.data) ? users.data : users.data?.items || []
  const courseList = Array.isArray(courses.data) ? courses.data : courses.data?.items || []
  const matchList = Array.isArray(matches.data) ? matches.data : matches.data?.items || []
  const missionList = Array.isArray(missions.data) ? missions.data : missions.data?.items || []
  const achList = Array.isArray(achievements.data) ? achievements.data : achievements.data?.items || []

  return (
    <>
      <PageHeader
        eyebrow="Panel de administración"
        title="Gestión de BetGO"
        description="Usuarios, contenido educativo, partidos y gamificación con operaciones CRUD completas. Acceso restringido por rol."
      />

      <div className="admin-banner">
        <ShieldCheck size={18} />
        Sesión con rol {user.rol}. Los cambios se aplican de inmediato en la base de datos del sistema.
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
            <StatCard label="Usuarios" value={xpLabel(metrics.data?.usuarios ?? 0)} icon={Users} />
            <StatCard label="Activos hoy" value={xpLabel(metrics.data?.activos_hoy ?? 0)} />
            <StatCard label="Lecciones completadas" value={xpLabel(metrics.data?.lecciones_completadas ?? 0)} icon={GraduationCap} />
            <StatCard label="Simulaciones" value={xpLabel(metrics.data?.simulaciones ?? 0)} icon={BarChart3} />
          </div>
          <div className="grid-2">
            <Card>
              <p className="eyebrow">XP medio</p>
              <h3 style={{ fontSize: 30, margin: '10px 0' }}>{xpLabel(metrics.data?.xp_medio ?? 0)} XP</h3>
              <p className="muted small">
                Media de XP por usuario registrado. Usa este indicador para ajustar la dificultad de misiones y umbrales de nivel.
              </p>
            </Card>
            <Card>
              <p className="eyebrow">Estado del sistema</p>
              <div className="row" style={{ marginTop: 10, gap: 8, flexWrap: 'wrap' }}>
                <Tag tone="mint">API operativa</Tag>
                <Tag>SQLite · db/betgo.sqlite</Tag>
                <Tag>Datos deportivos: ESPN</Tag>
                <Tag tone="lime">18+ · sin dinero real</Tag>
              </div>
              <Button variant="secondary" size="sm" style={{ marginTop: 14 }} onClick={syncMatches}>
                <RefreshCw size={14} /> Sincronizar datos deportivos
              </Button>
            </Card>
          </div>
        </>
      ) : null}

      {tab === 'users' ? (
        <CrudPanel
          title="Usuarios de la plataforma"
          hint="Gestión de cuentas, roles y estados."
          endpoint="/admin/users"
          notify={notify}
          canCreate={false}
          rows={userList}
          reload={users.reload}
          columns={[
            { key: 'nombre', label: 'Nombre' },
            { key: 'email', label: 'Correo' },
            { key: 'rol', label: 'Rol', render: (r) => <Tag tone={r.rol === 'admin' ? 'lime' : 'neutral'}>{r.rol}</Tag> },
            { key: 'nivel', label: 'Nivel' },
            { key: 'xp', label: 'XP' },
            { key: 'estado', label: 'Estado', render: (r) => <Tag tone={r.estado === 'activo' ? 'mint' : 'neutral'}>{r.estado}</Tag> },
          ]}
          fields={[
            { name: 'nombre', label: 'Nombre', required: true },
            { name: 'email', label: 'Correo', required: true },
            {
              name: 'rol',
              label: 'Rol',
              type: 'select',
              options: [
                { value: 'usuario', label: 'usuario' },
                { value: 'editor', label: 'editor' },
                { value: 'admin', label: 'admin' },
              ],
            },
            {
              name: 'estado',
              label: 'Estado',
              type: 'select',
              options: [
                { value: 'activo', label: 'activo' },
                { value: 'suspendido', label: 'suspendido' },
              ],
            },
            { name: 'xp', label: 'XP', type: 'number' },
            { name: 'saldo_virtual', label: 'Saldo virtual (BG)', type: 'number' },
          ]}
        />
      ) : null}

      {tab === 'content' ? (
        <>
          <div className="field" style={{ maxWidth: 360, marginBottom: 16 }}>
            <span>Ruta seleccionada para gestionar lecciones</span>
            <select value={courseId || ''} onChange={(e) => setCourseId(Number(e.target.value))}>
              {courseList.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.titulo}
                </option>
              ))}
            </select>
          </div>
          <CrudPanel
            title="Rutas de aprendizaje"
            endpoint="/courses"
            notify={notify}
            rows={courseList}
            reload={courses.reload}
            columns={[
              { key: 'orden', label: 'Nivel' },
              { key: 'codigo', label: 'Código' },
              { key: 'titulo', label: 'Título' },
              { key: 'xp_minimo', label: 'XP mín.' },
            ]}
            fields={[
              { name: 'codigo', label: 'Código', required: true },
              { name: 'titulo', label: 'Título', required: true },
              { name: 'descripcion', label: 'Descripción', type: 'textarea' },
              { name: 'orden', label: 'Orden', type: 'number' },
              { name: 'xp_minimo', label: 'XP mínimo', type: 'number' },
            ]}
          />
          <div style={{ height: 16 }} />
          <CrudPanel
            title="Lecciones de la ruta seleccionada"
            endpoint={courseId ? `/courses/${courseId}/lessons` : '/courses/1/lessons'}
            notify={notify}
            rows={lessons}
            reload={() => api.get(`/courses/${courseId}`).then((d) => setLessons(d.lecciones || []))}
            columns={[
              { key: 'orden', label: 'Orden' },
              { key: 'titulo', label: 'Título' },
              { key: 'minutos', label: 'Min' },
            ]}
            fields={[
              { name: 'titulo', label: 'Título', required: true },
              { name: 'resumen', label: 'Resumen' },
              { name: 'contenido', label: 'Contenido', type: 'textarea' },
              { name: 'minutos', label: 'Minutos', type: 'number', default: 8 },
              { name: 'orden', label: 'Orden', type: 'number' },
            ]}
          />
          <div style={{ height: 16 }} />
          <CrudPanel
            title="Preguntas del cuestionario"
            hint="Selecciona la lección en la tabla superior (editar) o aquí."
            endpoint="/questions"
            notify={notify}
            rows={questions}
            reload={() => lessons[0] && loadQuestions(lessons[0].id)}
            columns={[
              { key: 'enunciado', label: 'Enunciado' },
              { key: 'correcta', label: 'Correcta' },
            ]}
            fields={[
              { name: 'leccion_id', label: 'ID de lección', type: 'number', default: lessons[0]?.id || 1 },
              { name: 'enunciado', label: 'Enunciado', type: 'textarea', required: true },
              { name: 'opcion_a', label: 'Opción A', required: true },
              { name: 'opcion_b', label: 'Opción B', required: true },
              { name: 'opcion_c', label: 'Opción C', required: true },
              { name: 'opcion_d', label: 'Opción D', required: true },
              {
                name: 'correcta',
                label: 'Índice correcto',
                type: 'select',
                options: [
                  { value: 0, label: 'A (0)' },
                  { value: 1, label: 'B (1)' },
                  { value: 2, label: 'C (2)' },
                  { value: 3, label: 'D (3)' },
                ],
              },
            ]}
          />
        </>
      ) : null}

      {tab === 'matches' ? (
        <>
          <div className="row-between" style={{ marginBottom: 16 }}>
            <p className="muted small">
              Los partidos reales provienen de ESPN. Puedes editar campos educativos (cuotas, estado) o crear partidos propios.
            </p>
            <Button size="sm" onClick={syncMatches}>
              <RefreshCw size={14} /> Sincronizar desde ESPN
            </Button>
          </div>
          <CrudPanel
            title="Partidos"
            endpoint="/matches"
            notify={notify}
            rows={matchList}
            reload={matches.reload}
            columns={[
              { key: 'liga', label: 'Liga' },
              { key: 'equipo_local', label: 'Local' },
              { key: 'equipo_visit', label: 'Visitante' },
              { key: 'estado', label: 'Estado', render: (r) => <Tag tone={r.estado === 'en_vivo' ? 'mint' : 'neutral'}>{r.estado}</Tag> },
              { key: 'cuota_local', label: 'Cuota L' },
            ]}
            fields={[
              { name: 'liga', label: 'Liga', required: true },
              { name: 'equipo_local', label: 'Equipo local', required: true },
              { name: 'equipo_visit', label: 'Equipo visitante', required: true },
              { name: 'fecha', label: 'Fecha (ISO)', default: new Date().toISOString().slice(0, 16) },
              {
                name: 'estado',
                label: 'Estado',
                type: 'select',
                options: [
                  { value: 'programado', label: 'programado' },
                  { value: 'en_vivo', label: 'en_vivo' },
                  { value: 'finalizado', label: 'finalizado' },
                ],
              },
              { name: 'marcador_local', label: 'Marcador local', type: 'number' },
              { name: 'marcador_visit', label: 'Marcador visitante', type: 'number' },
              { name: 'cuota_local', label: 'Cuota local', type: 'number' },
              { name: 'cuota_empate', label: 'Cuota empate', type: 'number' },
              { name: 'cuota_visit', label: 'Cuota visitante', type: 'number' },
            ]}
          />
        </>
      ) : null}

      {tab === 'ai' ? <AiLab notify={notify} /> : null}

      {tab === 'game' ? (
        <>
          <CrudPanel
            title="Misiones diarias"
            endpoint="/missions"
            notify={notify}
            rows={missionList}
            reload={missions.reload}
            columns={[
              { key: 'tipo', label: 'Tipo' },
              { key: 'titulo', label: 'Título' },
              { key: 'xp', label: 'XP' },
              { key: 'objetivo', label: 'Objetivo' },
            ]}
            fields={[
              { name: 'tipo', label: 'Tipo', required: true },
              { name: 'titulo', label: 'Título', required: true },
              { name: 'descripcion', label: 'Descripción', type: 'textarea' },
              { name: 'xp', label: 'XP', type: 'number', default: 15 },
              { name: 'objetivo', label: 'Objetivo', type: 'number', default: 1 },
            ]}
          />
          <div style={{ height: 16 }} />
          <CrudPanel
            title="Logros"
            endpoint="/achievements"
            notify={notify}
            rows={achList}
            reload={achievements.reload}
            columns={[
              { key: 'codigo', label: 'Código' },
              { key: 'titulo', label: 'Título' },
              { key: 'condicion', label: 'Condición' },
            ]}
            fields={[
              { name: 'codigo', label: 'Código', required: true },
              { name: 'titulo', label: 'Título', required: true },
              { name: 'descripcion', label: 'Descripción', type: 'textarea' },
              { name: 'condicion', label: 'Condición', required: true },
            ]}
          />
        </>
      ) : null}
    </>
  )
}
